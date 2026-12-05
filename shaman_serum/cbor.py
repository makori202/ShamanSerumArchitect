import struct
def loads(b):
    v,i=_d(b,0)
    assert i==len(b),(i,len(b))
    return v
def _arg(b,i,ai):
    if ai<24: return ai,i
    n={24:1,25:2,26:4,27:8}[ai]
    return int.from_bytes(b[i:i+n],'big'),i+n
def _d(b,i):
    ib=b[i]; i+=1; mt=ib>>5; ai=ib&31
    if mt==7:
        if ai==20: return False,i
        if ai==21: return True,i
        if ai==22: return None,i
        if ai==25: return struct.unpack('>e',b[i:i+2])[0],i+2
        if ai==26: return F32(struct.unpack('>f',b[i:i+4])[0]),i+4
        if ai==27: return struct.unpack('>d',b[i:i+8])[0],i+8
        raise ValueError('simple %d'%ai)
    n,i=_arg(b,i,ai)
    if mt==0: return n,i
    if mt==1: return -1-n,i
    if mt==2: return bytes(b[i:i+n]),i+n
    if mt==3: return b[i:i+n].decode('utf8'),i+n
    if mt==4:
        l=[]
        for _ in range(n):
            v,i=_d(b,i); l.append(v)
        return l,i
    if mt==5:
        m={}
        for _ in range(n):
            k,i=_d(b,i); v,i=_d(b,i); m[k]=v
        return m,i
    raise ValueError('mt %d'%mt)
class F32(float): pass   # force float32 on write
def dumps(v):
    o=bytearray(); _e(v,o); return bytes(o)
def _hd(o,mt,n):
    if n<24: o.append(mt<<5|n)
    elif n<256: o+=bytes([mt<<5|24,n])
    elif n<65536: o+=bytes([mt<<5|25])+n.to_bytes(2,'big')
    elif n<2**32: o+=bytes([mt<<5|26])+n.to_bytes(4,'big')
    else: o+=bytes([mt<<5|27])+n.to_bytes(8,'big')
def _e(v,o):
    if v is None: o.append(0xf6)
    elif v is True: o.append(0xf5)
    elif v is False: o.append(0xf4)
    elif isinstance(v,int):
        if v>=0: _hd(o,0,v)
        else: _hd(o,1,-1-v)
    elif isinstance(v,F32): o.append(0xfa); o+=struct.pack('>f',v)
    elif isinstance(v,float): o.append(0xfb); o+=struct.pack('>d',v)
    elif isinstance(v,bytes): _hd(o,2,len(v)); o+=v
    elif isinstance(v,str):
        s=v.encode(); _hd(o,3,len(s)); o+=s
    elif isinstance(v,list):
        _hd(o,4,len(v))
        for x in v: _e(x,o)
    elif isinstance(v,dict):
        _hd(o,5,len(v))
        for k,x in v.items(): _e(k,o); _e(x,o)
    else: raise TypeError(type(v))
