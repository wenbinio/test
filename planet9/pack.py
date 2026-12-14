import re
def pack_prov(p):
    m=re.match(r'^(\d{2})(\d{2}) ([A-Z])([A-Z])(\d*)$',p.strip())
    if not m: return None
    cen={'18':'I','19':'J','20':'K'}[m.group(1)]; n=int(m.group(5)) if m.group(5) else 0
    if n<100: c=f'{n:02d}'
    elif n<620: c='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'[n//10-10]+str(n%10)
    else: return None
    return cen+m.group(2)+m.group(3)+c+m.group(4)
