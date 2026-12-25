"""Save a public, redacted incident record from the local generation receipt. No network requests."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone,timedelta
import json
h=Path(__file__).resolve().parent
p=h.parents[1]
build=p.parents[1]/'build/infron'
def load(f):return json.loads(f.read_text())
def digest(f):return sha256(f.read_bytes()).hexdigest()
trial=load(h/'trials.json')
j,=trial['jobs']
saved=load(build/'jobs'/(j['name']+'.json'))
receipt=load(build/'receipts'/(j['name']+'.json'))
assert digest(h/'trials.json')==saved['prompt_book_sha256']
assert j['payload_local']==saved['payload_local']
assert receipt['status']=='unconfirmed' and 'POST 503' in receipt['reason'] and 'No available providers for model' in receipt['reason'] and not receipt.get('task_id')
assert [(p/x['rel']).is_file() and digest(p/x['rel'])==x['sha256'] for x in j['input_map']]==[True]*5
assert [a['rel']for a in j['input_map']]==saved['payload_local']['image_urls']
assert (h/'director.txt').read_text().strip()==saved['payload_local']['prompt']
rec=dict(status='unconfirmed',model=receipt['model'],seconds=receipt['duration'],resolution=receipt['resolution'],requested_at=datetime.fromtimestamp(receipt['created'],timezone(timedelta(hours=8))).isoformat(),submitted=1,task_id_received=False,output_received=False,billed=receipt['cost'],reserved=receipt['reserve'],inputs=[v['code']for v in j['input_map']],prompt_sha256=digest(h/'director.txt'),request_sha256=digest(h/'trials.json'),reason='HTTP 503 · 暂无可用供应商',generation_error='No available providers for model',asset_upload=dict(active=0,assets=5,diagnostic_asset='M01',code='AccessDenied',action='ark:CreateAssetGroup'),docs=j['docs'])
(h/'result.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
note=f'''Infron 技术支持团队，你们好。

请协助核查 Seedance 2.5 参考生视频的两处服务异常。

模型为 {rec['model']}。
请求时间为 {rec['requested_at']}。调用地区及上游路由请按贵方记录核查。

1. 向 /v1/upload/resources 上传项目中的 5 张 PNG 后均未获得可用素材编号。查询其中 1 张的 /v1/status/resources 记录时，服务端返回 AccessDenied，提示缺少 ark:CreateAssetGroup 权限。请核查当前路由是否已开通对应的素材库权限。
2. 向 /v1/videos/generations 提交一次请求，参数为 720p、30 秒、16:9、5 张参考图、原生声音。请求返回 HTTP 503，错误为 No available providers for model，未取得 task_id。请核查该模型当前是否有可用供应商、接入要求以及本次请求是否产生计费。

谢谢。'''
(h/'support.txt').write_text(note+'\n')
print(rec['requested_at'],rec['reason'],rec['inputs'])
