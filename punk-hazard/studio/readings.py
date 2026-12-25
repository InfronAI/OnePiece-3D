"""Source in/out points of the recast dialogue and the two-take programme.
Timestamps are integral milliseconds. The first reading uses a frozen reel of
these six excerpts from its original per-role stems, gapless in this order.
"""
SELECTION=[
    ('S1',6340,8730,'抢着回答，收住尾音'),
    ('S2',12940,14790,'压低声音，留半拍'),
    ('S4',38080,40540,'重音落在「火山」'),
    ('K6',56150,59430,'说完前半句，停一下换气'),
    ('S5',60000,62780,'压低起音，短促回应'),
    ('K8',95620,97890,'只够再问一句话')]
def programme():
    t=100
    slots=[]
    for k,a,b,note in SELECTION:
        for take in (0,1):
            end=t+b-a
            slots.append([k,take,t/1000,end/1000])
            t=end+ (300 if take==0 else 720)
    return slots,(t-480)/1000
