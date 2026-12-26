"""Same strict check for the pictures of the first factory and the new one"""
from judge import *
for i in ('P044', 'P113', 'P154', 'C_KFC'):
    D = folder(i); P = load(D + '/plan.json'); w, h = P['size']; a = Image.open(f'{ROOT}/work_v1_pictures/{i}.jpg'); w1 = int(w * 620 / h); a.crop((w1 + 10, 44, 2 * w1 + 10, 664)).resize((w, h)).save(D + '/v1_photo.jpg', quality=92); print(i, 'first factory', judge(i, 'v1_photo.jpg')[0], '-> now', judge(i)[0], judge(i)[3], flush=True)
