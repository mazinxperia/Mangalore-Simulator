"""After check_exe.py: takes the test version and its files out of the finished game and names the start file Mangalore.exe. Only touches files the build made."""
import os, shutil
import os as _o; R = _o.environ.get('NSC_OUT', r'D:\NorthernSkyCity_Beta') + r'\Windows'; N = R + r'\NorthernSkyCity'
for f in (R + r'\NorthernSkyCity.exe', N + r'\Binaries\Win64\NorthernSkyCity.exe', R + r'\Manifest_NonUFSFiles_Win64.txt', R + r'\Manifest_UFSFiles_Win64.txt', R + r'\Engine\Extras\Redist\en-us\vc_redist.arm64.exe'):
    if os.path.exists(f): os.remove(f)
shutil.rmtree(N + r'\Saved', ignore_errors=True); shutil.rmtree(r'D:\NorthernSkyCity_BuildFiles', ignore_errors=True)
a = R + r'\NorthernSkyCity-Win64-Shipping.exe'
if os.path.exists(a): os.replace(a, R + r'\Mangalore.exe')
print(os.listdir(R), round(sum(os.path.getsize(os.path.join(d, f)) for d, _, x in os.walk(R) for f in x) / 2**30, 2), 'GB')
