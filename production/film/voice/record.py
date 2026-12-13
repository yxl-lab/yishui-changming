"""Local Qwen3-TTS on Apple Silicon. Models are read from .local/model only."""
import argparse, os, json, time
from pathlib import Path
from score import CUES, STYLE, text
HERE = Path(__file__).resolve().parent
CACHE=HERE/'.local'
os.environ.update(HF_HOME=str(CACHE/'hf'),HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',
                  TOKENIZERS_PARALLELISM='false',HF_HUB_DISABLE_TELEMETRY='1')
import mlx.core as mx
from mlx_audio.tts.utils import load_model
import numpy as np
from scipy.io import wavfile


def record(items, target, seed, temp, chunk):
    if not all(Path(item['id']).name==item['id'] for item in items):
        raise ValueError('Expected simple take names.')
    target.mkdir(exist_ok=False,parents=True)
    assert all(not (target/(item['id']+'.wav')).exists() for item in items)
    out=dict(seed=seed,temperature=temp,items=items,chunk=chunk)
    (target/'settings.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print('Recording',target,flush=True)
    for i in range(0,len(items),chunk):
        mx.random.seed(seed+i)
        generate(items[i:i+chunk],target,temp)


def generate(items,target,temp):
    t0=time.monotonic()
    for j,result in enumerate(model.batch_generate(texts=[item['text'] for item in items],
            voices=[item['voice'] for item in items], instructs=[item['style'] for item in items],
            temperature=temp,lang_code='Chinese',max_tokens=164)):
        idx=getattr(result,'sequence_idx',j)
        if idx is None: idx=j
        key=items[idx]['id']
        x=np.asarray(result.audio,dtype='f').ravel()
        assert result.sample_rate==24000 and np.all(np.isfinite(x)) and np.max(np.abs(x))>.001
        path=target/(key+'.wav')
        assert not path.exists()
        wavfile.write(path,24000,x)
        print(key, round(len(x)/24000,3), 's',round(time.monotonic()-t0,2),'s elapsed',flush=True)
    mx.clear_cache()


if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('folder')
    arg.add_argument('--voices',nargs='+',default=['dylan'])
    arg.add_argument('--cues',default=''.join(CUES))
    arg.add_argument('--seed',type=int,default=7721)
    arg.add_argument('--temperature',type=float,default=.69)
    arg.add_argument('--settings',type=Path)
    arg.add_argument('--chunk',type=int,default=4)
    arg.add_argument('--cpu',action='store_true')
    arg.add_argument('--next',type=Path,help='A second settings file. The file stem names the output directory.')
    args=arg.parse_args()
    target=HERE/args.folder
    if args.settings:
        batch=json.loads(args.settings.read_text())
    else:
        items=[]
        for v in args.voices:
            for key in args.cues:
                items.append(dict(id=v+'-'+key,voice=v,text=text(key),style=STYLE+CUES[key][-1]))
        batch=dict(items=items,seed=args.seed,temperature=args.temperature)
    if args.cpu:
        mx.set_default_device(mx.cpu)
    else:
        mx.set_cache_limit(220*1024**2)
    print('Loading local model',flush=True)
    model=load_model((CACHE/'model').resolve())
    # Preserve Dylan's speaker embedding while requesting the standard
    # Chinese language ID for the optional dylan_cn audition.
    voices=model.config.talker_config.spk_id
    voices['dylan_cn']=voices['dylan']
    record(batch['items'],target,batch['seed'],batch['temperature'],batch.get('chunk',len(batch['items']) if args.settings else args.chunk))
    if args.next:
        batch=json.loads(args.next.read_text())
        record(batch['items'],HERE/args.next.stem,batch['seed'],batch['temperature'],batch.get('chunk',args.chunk))
