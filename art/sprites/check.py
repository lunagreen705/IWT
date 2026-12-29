"""Validate original source files, layered PSD, and 108 sprite reconstructions.
Requires Pillow for pixel inspection, ffprobe is optional.
"""
from pathlib import Path
from hashlib import sha256
import json, struct, wave, shutil, subprocess
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'art'
def digest(b): return sha256(b).hexdigest()
def unpack(fmt,b,pos): return struct.unpack_from('>'+fmt,b,pos)
def psd_records(path):
    b=path.read_bytes()
    assert b[:6]==b'8BPS\0\1'
    assert unpack('HIIHH',b,12)==(4,1536,1024,8,3)
    pos=26
    for _ in range(2): pos+=4+unpack('I',b,pos)[0]
    section=unpack('I',b,pos)[0];pos+=4
    n=unpack('I',b,pos)[0];pos+=4
    count=abs(unpack('h',b,pos)[0]);pos+=2
    assert section>=n and count==10
    records=[]
    for _ in range(count):
        y,x,y2,x2,c=unpack('iiiiH',b,pos);pos+=18
        channels=[]
        for _ in range(c):
            ch,length=unpack('hI',b,pos);pos+=6
            channels.append((ch,length))
        sig,mode,opacity,clip,flags,pad,extra=unpack('4s4sBBBBI',b,pos);pos+=16
        end=pos+extra
        for _ in range(2):pos+=4+unpack('I',b,pos)[0]
        name=b[pos+1:pos+1+b[pos]].decode('ascii');pos=end
        assert sig==b'8BIM' and mode==b'norm' and opacity==255 and not clip
        assert {c for c,_ in channels}=={-1,0,1,2}
        records.append((name,(x,y,x2,y2),flags,channels))
    # Pillow's PSD layer seeking assumes a particular channel order; read this source's
    # PackBits channels by ID directly, validating their decoded dimensions.
    def decode_packbits(buf,width):
        out=bytearray();i=0
        while i<len(buf):
            code=buf[i];i+=1
            if code<=127:
                length=code+1;out.extend(buf[i:i+length]);i+=length
            elif code>=129:
                out.extend(bytes([buf[i]])*(257-code));i+=1
        assert len(out)==width
        return bytes(out)
    result={}
    for name,rect,flags,channels in records:
        x,y,x2,y2=rect;w,h=x2-x,y2-y;planes={}
        for ch,length in channels:
            data=b[pos:pos+length];pos+=length
            assert len(data)==length
            compression=unpack('H',data,0)[0]
            if compression==0: pixels=data[2:]
            elif compression==1:
                sizes=unpack(str(h)+'H',data,2)
                at=2+2*h;pixels=bytearray()
                for size in sizes:
                    pixels.extend(decode_packbits(data[at:at+size],w));at+=size
                assert at==len(data)
            else: raise ValueError(f'Unsupported compression {compression}')
            assert len(pixels)==w*h
            planes[ch]=Image.frombytes('L',(w,h),bytes(pixels))
        result[name]=(rect,flags,Image.merge('RGBA',[planes[k] for k in (0,1,2,-1)]))
    return result
def main():
    inv=json.loads((ART/'source-import.json').read_text())
    assert len(inv)==148 and len({x['path'] for x in inv})==148
    for x in inv:
        b=(ROOT/x['path']).read_bytes()
        assert x['bytes']==len(b) and x['sha256']==digest(b),x['path']
    expected=json.loads((ART/'sprites/rgba-sha256.json').read_text())
    count=0
    for group in ('A01','A02'):
        p=ART/'sprites'/group
        for a in json.loads((p/'index.json').read_text())['actors']:
            body=Image.open(p/a['body']).convert('RGBA')
            atlas=Image.open(p/a['faces']).convert('RGBA')
            x,y=a['dest'];w,h=a['tile'];who=a['id']
            assert body.size==(1024,1536) and atlas.size==(3*w,3*h)
            layers=psd_records(ART/'a02/source'/group/(who+'.psd'))
            bodykey=group+'_'+who+'_body'
            assert set(layers)=={bodykey,*a['order']}
            box,flag,psbody=layers[bodykey]
            assert box==(0,0,1024,1536) and not flag&2
            assert psbody.tobytes()==body.tobytes()
            for i,key in enumerate(a['order']):
                tile=atlas.crop((i%3*w,i//3*h,(i%3+1)*w,(i//3+1)*h))
                rect,flag,psface=layers[key]
                assert rect==(x,y,x+w,y+h) and bool(flag&2)==(i!=0)
                assert psface.tobytes()==tile.tobytes(),(group,who,key)
                composite=body.copy();composite.paste(tile,(x,y))
                assert digest(composite.tobytes())==expected[f'{group}/{who}/{key}']
                count+=1
    assert count==108 and len(expected)==108
    for group,n in [('a01',13),('a02',3)]:
        p=ART/group
        meta=json.loads((p/'audio/levels.json').read_text())
        assert len(meta)==n
        for item in meta:
            name=item['id'];wav=p/'audio/master'/(name+'.wav');ogg=p/item['game']
            with wave.open(str(wav)) as w:
                assert w.getsampwidth()==3 and w.getframerate()==48000
                assert w.getnframes()==round(item['seconds']*48000)
                assert w.getnchannels()==item.get('channels',1)
                assert len(w.readframes(w.getnframes()))==w.getnframes()*w.getnchannels()*3
                channels=w.getnchannels()
            if shutil.which('ffprobe'):
                data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,sample_rate,channels,duration','-of','json',str(ogg)]))['streams'][0]
                assert data['codec_name']=='vorbis' and int(data['sample_rate'])==48000 and data['channels']==channels
                assert abs(float(data['duration'])-item['seconds'])<.02
    p=ART/'a01/effects'
    for a in json.loads((p/'atlas.json').read_text()):
        w,h=a['frame'];cols=a['columns'];rows=(a['count']+cols-1)//cols
        assert Image.open(p/(a['id']+'.png')).size==(w*cols,h*rows)
    p=ART/'a02/effects'
    data=json.loads((p/'atlas.json').read_text());w,h=data['frame']
    for a in data['tracks']:
        assert Image.open(p/a['file']).size==(w*a['cols'],h*a['rows'])
        assert Image.open(p/a['still']).size==(w,h)
    for f in (ART/'a02/glass').glob('*.png'):
        assert Image.open(f).size==((400,460) if f.stem=='lead' else (800,920))
    a=Image.open(ART/'a02/props/sheet_w17_old.png').convert('RGBA')
    b=Image.open(ART/'a02/props/sheet_w17_new.png').convert('RGBA')
    assert a.size==b.size==(1114,300)
    from PIL import ImageChops
    diff=ImageChops.difference(a,b)
    # All differences stay in fifth window; compare RGBA including alpha.
    assert diff.getbbox(alpha_only=False) and diff.getbbox(alpha_only=False)==(656,81,750,227) and sum(px!=(0,0,0,0) for px in diff.getdata())==5204
    print('OK 148 source files; 12 PSDs / 120 layers; 108 pixel-identical sprites; 16 WAV/OGG pairs; atlas and glass dimensions; W-17 aligned')
if __name__=='__main__':main()
