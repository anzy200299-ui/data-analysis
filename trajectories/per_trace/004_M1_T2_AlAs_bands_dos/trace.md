# M1_T2_AlAs_bands_dos

- 来源: `eval-recovered/qwen4-max`
- 教师: qwen4-max
- 判分: 0.9991
- 题型: bands_dos
- 轮数: 16
- GPT 价值评分: 4/5 (保留)

## 题面

```
For AlAs (zincblende, space group F-43m, 2 atoms per primitive cell), run a full bands + DOS workflow on the initial structure provided below:
(1) SCF on an appropriate k-mesh,
(2) NSCF along a high-symmetry k-path for band structure,
(3) NSCF on a denser k-mesh for DOS.

Use the Python package `seekpath` (`seekpath.get_path`) to derive the high-symmetry k-path from the initial structure — do not hand-pick the path. Choose appropriate convergence parameters, k-mesh densities, and other numerical settings. Report:

- `band_gap_ev`: the band gap in eV; for metals report `0`
- `gap_type`: one of `direct`, `indirect`, or `metal` (if the material has no gap)
- `vbm_k_label`, `cbm_k_label`: VBM and CBM k-point labels using seekpath's label convention; for metals report `metal` for both

and produce the DOS curve.

The DOS NSCF (step 3) must use `occupations='tetrahedra'` (Blochl tetrahedron method) so that the Fermi energy line is printed in the NSCF output and dos.x computes the DOS without arbitrary smearing.

When running dos.x, use a sufficiently wide energy window so that the output
covers all valence and conduction band states the calculation produced. The
simplest approach is to omit `Emin`/`Emax` (let dos.x use defaults derived
from the eigenvalue range), or set them generously wide (e.g. `Emin = -30 eV`,
`Emax = +30 eV` — dos.x will silently clip to the actual eigenvalue extent).

DO NOT modify `dos.dat` after `dos.x` finishes. Submit the raw `dos.dat` file path via `task_
```

## 逐轮过程

### 第 1 轮

**思考**:

> 
> Let me make a plan: AlAs zincblende primitive cell (FCC primitive vectors at 60° angles). Use seekpath to get the path. GBRV USPP PBE, Al (3 valence electrons?) GBRV Al.pbe-spn-kjpaw... Al GBRV usually has 3 valence electrons, and As has 5? Let me check the UPF headers. Cutoffs: GBRV recommends about 40 Ry wavefunction cutoff, 200 Ry rho (for USPP, maybe 8x). Use ecutwfc=45, ecutrho=360. SCF mesh is 12x12x12 (or 8x8x8 which converges enough). Bands NSCF path from seekpath (about 20 points per segment). DOS NSCF is 16x16x16 tetrahedra. Number of bands: nbnd=16 or so for DOS to cover conduction band states.
> 
> First, let me check the environment.
> 

**动作** `bash`:
```bash
ls; cat task_prompt.txt | head -30; ls pseudos; head -30 pseudos/Al.upf; grep -i z_valence pseudos/Al.upf pseudos/As.upf
```

**工具返回**: `{"stdout": "bash.log\npseudos\ntask_prompt.txt\ntranscript.json\nFor AlAs (zincblende, space group F-43m, 2 atoms per primitive cell), run a full bands + DOS workflow on the initial structure provided below:\n(1) SCF on …`

### 第 2 轮

**思考**:

> 
> Al has 3 valence electrons, As probably has 5 → total 8 electrons, 4 occupied bands. For bands, use nbnd=12, and 16 for DOS. GBRV: Al's recommended cutoff is 40 Ry, As probably 40-45. Use ecutwfc=50, ecutrho=400 (safe).
> 
> Set up seekpath. The given structure: primitive FCC lattice with a=4.054 (length of primitive vector). Actually, in FCC the conventional lattice constant a_c ≈ 4.054*sqrt(2)=5.733 Å — the lattice constant of AlAs is 5.66 Å; close enough, so treat it as the given initial structure without relaxation (the task says relaxation is not explicitly stated; the workflow is just SCF/NSCF). Don't relax.
> 
> Build the structure using pymatgen/ase from the lattice parameters. The given angles are 60° each — FCC primitive vectors. Compute the lattice vectors from a,b,c,alpha,beta,gamma, and use seekpath.get_path with the structure (lattice, positions, numbers). Al=13, As=33.
> 
> After that, generate the k-path with explicit points (crystal coordinates in the primitive reciprocal basis, following seekpath's point_coordinates). Use about 30 points per segment. Path: for FCC, typically GAMMA-X-U|K-GAMMA-L-W-X.
> 
> Plan for inputs:
> - scf.in: 12x12x12 Monkhorst-Pack, no offset (shift 0 0 0) …(截断)

**动作** `bash`:
```bash
grep -i z_valence pseudos/As.upf; which pw.x bands.x dos.x; python -c "import seekpath; print(seekpath.__version__)"
```

**动作** `write_file` → `setup_path.py` (1890 字符)

**工具返回**: `{"stdout": "/root/dft-bench/qe-bin/pw.x\n/root/dft-bench/qe-bin/bands.x\n/root/dft-bench/qe-bin/dos.x\n2.2.2\n\n\n", "stderr": "", "exit_code": 0}`

**工具返回**: `{"bytes_written": 1890, "path": "setup_path.py"}`

### 第 3 轮

**思考**:

> 
> The z_valence of As didn't get output? Did the first grep return nothing? Actually, stdout only shows things like which pw.x. grep -i z_valence pseudos/As.upf output nothing — maybe As.upf has different capitalization. Let me check. Also, I'll run setup_path too.
> 

**动作** `bash`:
```bash
python setup_path.py; grep -i -A2 "Z valence" pseudos/As.upf | head; head -5 pseudos/As.upf
```

**工具返回**: `{"stdout": "    5.00000000000      Z valence\n  -39.93046173160      Total energy\n    0.00000    0.00000 Suggested cutoff for wfc and rho\n<PP_INFO>\nGenerated using Vanderbilt code, version   7  3  6                   …`

### 第 4 轮
**动作** `bash`:
```bash
sed -i "s/, reference='hpkot'//" setup_path.py && python setup_path.py
```

**工具返回**: `{"stdout": "spacegroup: F-43m 216\nprimitive lattice:\n [[0.         2.86662484 2.86662484]\n [2.86662484 0.         2.86662484]\n [2.86662484 2.86662484 0.        ]]\npositions: [[ 0.    0.    0.  ]\n [-0.25  0.75  0.75…`

### 第 5 轮

**思考**:

> 
> Seekpath returned a primitive lattice different from the one given (a different primitive orientation) and position As at [-0.25, 0.75, 0.75]. For QE, either the original cell or seekpath's primitive cell can be used, but the k-points must be consistent with the cell used. Easiest approach: use seekpath's primitive_lattice and primitive_positions in QE, so that the crystal k-coordinates directly match seekpath. As at -0.25, 0.75, 0.75 is equivalent to 0.75... by translation? In fcc primitive coordinates, adding lattice translation... [-0.25, 0.75, 0.75] + [1, 0, 0] = [0.75, 0.75, 0.75]. Actually, fractional coordinate +1 is a lattice vector, so they're equivalent. Good — same structure. Use seekpath's primitive cell.
> 
> Cartesian lattice: a_conv = 5.73325. AlAs experimental value a=5.661; the given value is larger, but no problem, use it as given.
> 
> Next write the input. ecutwfc: GBRV recommends 40 Ry; use 50 Ry, ecutrho 400 Ry. 8 electrons → nbnd=16.
> 
> SCF: 12x12x12 MP mesh, fixed occupations, conv_thr 1e-10, mixing_beta 0.7.
> 
> Bands: calculation='bands', K_POINTS crystal with 180 points, weights all 1 (weights are ignored in bands). nbnd=16.
> 
> DOS nscf: calculation='nscf', automatic 1 …(截断)

**说**: Seekpath gives the standard FCC path Γ–X–U|K–Γ–L–W–X. I'll use seekpath's primitive cell so k-coordinates match its convention. Now writing QE inputs.

**动作** `bash`:
```bash
mkdir -p runs/alas/tmp
python - <<'EOF'
import json
d=json.load(open('seekpath.json'))
lat=d['primitive_lattice']; pos=d['primitive_positions']
hdr_ctrl = """&CONTROL
 calculation = '{calc}',
 prefix = 'alas',
 outdir = './tmp',
 pseudo_dir = '../../pseudos',
 verbosity = 'high',
/
&SYSTEM
 ibrav = 0,
 nat = 2, ntyp = 2,
 ecutwfc = 50.0, ecutrho = 400.0,
 nbnd = {nbnd},
 occupations = '{occ}',
/
&ELECTRONS
 conv_thr = 1.0d-10,
 mixing_beta = 0.7,
 diagonalization = 'david',
/
"""
cell = "CELL_PARAMETERS angstrom\n" + "".join("  %.10f %.10f %.10f\n"%tuple(v) for v in lat)
species = "ATOMIC_SPECIES\n Al 26.9815 Al.upf\n As 74.9216 As.upf\n"
positions = "ATOMIC_POSITIONS crystal\n Al %.10f %.10f %.10f\n As %.10f %.10f %.10f\n"%(tuple(pos[0])+tuple(pos[1]))

scf = hdr_ctrl.format(calc='scf',nb
```

**工具返回**: `{"stdout": "inputs written\n&CONTROL\n calculation = 'scf',\n prefix = 'alas',\n outdir = './tmp',\n pseudo_dir = '../../pseudos',\n verbosity = 'high',\n/\n&SYSTEM\n ibrav = 0,\n nat = 2, ntyp = 2,\n ecutwfc = 50.0, ecu…`

### 第 6 轮
**动作** `bash`:
```bash
cd runs/alas && mpirun -np 4 pw.x -in scf.in > scf.out 2>&1; grep -E "JOB DONE|convergence has|!    total energy|highest occupied" scf.out | tail
```

**工具返回** ✅ JOB DONE: `{"stdout": "     highest occupied, lowest unoccupied level (ev):     4.5239    6.0188\n!    total energy              =     -47.05147626 Ry\n     convergence has been achieved in   8 iterations\n   JOB DONE.\n\n\n", "std…`

### 第 7 轮

**思考**:

> 
> SCF done, 9 seconds. Next is band NSCF (180 k-points) — probably a few minutes. Run it and wait.
> 

**说**: SCF converged in 9 s. Now the bands NSCF along the seekpath path.

**动作** `bash`:
```bash
cd runs/alas && mpirun -np 4 pw.x -in bands.in > bands.out 2>&1; grep -c "JOB DONE" bands.out; grep -E "highest occupied" bands.out | tail -2
```

**工具返回**: `{"stdout": "1\n\n\n", "stderr": "", "exit_code": 0}`

### 第 8 轮
**动作** `bash`:
```bash
cd runs/alas && mpirun -np 4 bands.x -in bands_pp.in > bands_pp.out 2>&1; grep "JOB DONE" bands_pp.out; ls -la bands.dat*; mpirun -np 4 pw.x -in nscf_dos.in > nscf_dos.out 2>&1; grep -E "JOB DONE|the Fermi energy is|highest occupied" nscf_dos.out | tail -3
```

**工具返回** ✅ JOB DONE: `{"stdout": "   JOB DONE.\n-rw-r--r-- 1 root root 33691 12月  9 17:21 bands.dat\n-rw-r--r-- 1 root root     0 12月  9 17:21 bands.dat.gnu\n     the Fermi energy is     5.8784 ev\n   JOB DONE.\n\n\n", "stderr": "", "exit_cod…`

### 第 9 轮

**思考**:

> 
> bands.dat.gnu is 0 bytes — because lsym=.false. and no_overlap is true? Normally bands.x should write .gnu anyway. Hmm, maybe with lsym=.false., the .gnu output... actually, bands.x writes filband.gnu when... let's check bands_pp.out. bands.dat is 33KB — check whether eigenvalues are included. Format of bands.dat: first line has nbnd, nks, then k-points and eigenvalues. Should be fine. The .gnu being empty might be due to lsym=.false. Not needed for the task.
> 
> Next, run dos.x, then compute the gap from the eigenvalues in bands.out. The tetrahedron Fermi energy from nscf is 5.8784 eV. In SCF, the highest occupied state at the sampled k-points is 4.5239 (VBM is probably ~5.88 at GAMMA). Let's parse the band eigenvalues and k-points from bands.out to find the VBM/CBM.
> 

**动作** `bash`:
```bash
cd runs/alas && mpirun -np 4 dos.x -in dos_pp.in > dos_pp.out 2>&1; grep "JOB DONE" dos_pp.out; head -3 dos.dat; wc -l dos.dat; head -2 bands.dat; cat bands_pp.out | tail -20
```

**工具返回** ✅ JOB DONE: `{"stdout": "   JOB DONE.\n#  E (eV)   dos(E)     Int dos(E) EFermi =    5.878 eV\n  -7.155  0.0000E+00  0.0000E+00\n  -7.105  0.9034E-01  0.2162E-02\n697 dos.dat\n &plot nbnd=  16, nks=   180 /\n            0.000000  0.0…`

### 第 10 轮

**思考**:

> 
> Problem: bands.x with no_overlap=.true. terminated at "two consecutive same k" — in my path, the endpoint of one segment is duplicated with the starting point of the next segment (e.g., X–U ends at U, K–GAMMA starts at K — no duplicate there; X–U ends at U, and the next K is different; GAMMA appears at the end of K–GAMMA and the start of GAMMA–L → duplicate; L ends and L starts → duplicate; W ends and W starts → duplicate). So bands.dat only contains the first 90 k-points (up to the second GAMMA?). nks=180 is in the header, but the data may be truncated. It was written as &plot nbnd=16, nks=180, but it terminated early → bands.dat is incomplete.
> 
> Fix: use no_overlap=.false. (default). This can handle consecutive identical k-points... actually, this message comes from punch_plottable_bands when no_overlap=.true. With no_overlap=.false., bands.x writes out the overlapping bands without any problem. Alternatively, remove duplicate k-points from the path (keep the discontinuity U|K, but avoid duplication at segment joins). Easiest approach: rebuild the k-path by skipping the starting point of a segment if it equals the immediately preceding point, and rerun the bands NSCF (only 60 sec …(截断)

**说**: bands.x stopped early at duplicated k-points where segments join. I'll deduplicate consecutive identical points (keeping the U|K discontinuity) and rerun.

**动作** `bash`:
```bash
python - <<'EOF'
import json, numpy as np
d=json.load(open('seekpath.json'))
pts=d['point_coords']
kpoints=[]; klabels=[]
for l1,l2 in d['path']:
    p1=np.array(pts[l1]); p2=np.array(pts[l2])
    n=30
    seg=[p1+(p2-p1)*t for t in np.linspace(0,1,n)]
    if kpoints and np.allclose(seg[0],kpoints[-1]):
        # label the existing last point with l1 too, skip duplicate
        klabels[-1]=(klabels[-1][0], klabels[-1][1])  # keep prior label
        seg=seg[1:]
    start=len(kpoints)
    kpoints.extend(seg)
    if not (klabels and klabels[-1][0]==start-1):
        klabels.append((start,l1))
    klabels.append((len(kpoints)-1,l2))
d['kpoints']=[list(map(float,k)) for k in kpoints]; d['klabels']=klabels
json.dump(d,open('seekpath.json','w'),indent=1)
txt=open('runs/alas/bands.in').read()
hea
```

**工具返回**: `{"stdout": "nk= 176 labels: [(0, 'GAMMA'), (29, 'X'), (58, 'U'), (88, 'GAMMA'), (117, 'L'), (146, 'W'), (175, 'X')]\n\n\n", "stderr": "", "exit_code": 0}`

### 第 11 轮

**思考**:

> 
> Wait, about the labels: segment K–GAMMA starts from index 59 (K), but my deduplication logic failed to record the K label (the label list jumps from U at index 58 to GAMMA at index 88). The K label at index 59 is missing. Let me fix klabels manually: K is at index 59. Segments: GAMMA(0)-X(29), X(29)-U(58), K(59)-GAMMA(88), GAMMA(88)-L(117), L(117)-W(146), W(146)-X(175). For gap analysis, all labels are needed. Let me fix the json.
> 

**动作** `bash`:
```bash
python - <<'EOF'
import json
d=json.load(open('seekpath.json'))
d['klabels']=[(0,'GAMMA'),(29,'X'),(58,'U'),(59,'K'),(88,'GAMMA'),(117,'L'),(146,'W'),(175,'X')]
json.dump(d,open('seekpath.json','w'),indent=1)
print(d['klabels'])
EOF
cd runs/alas && mpirun -np 4 pw.x -in bands.in > bands.out 2>&1 && mpirun -np 4 bands.x -in bands_pp.in > bands_pp.out 2>&1; grep "JOB DONE" bands.out bands_pp.out; head -1 bands.dat; wc -l bands.dat bands.dat.gnu
```

**工具返回** ✅ JOB DONE: `{"stdout": "[(0, 'GAMMA'), (29, 'X'), (58, 'U'), (59, 'K'), (88, 'GAMMA'), (117, 'L'), (146, 'W'), (175, 'X')]\nbands.out:   JOB DONE.\nbands_pp.out:   JOB DONE.\n &plot nbnd=  16, nks=   176 /\n  529 bands.dat\n 2832 ba…`

### 第 12 轮

**思考**:

> 
> bands.dat is complete (176 k-points, 16 bands). Next, analyze the gap: parse the eigenvalues from bands.dat (or bands.out). VBM = the maximum value of band 4 across all k-points; CBM = the minimum value of band 5. Identify the k-labels. Also cross-check against the eigenvalues from the DOS nscf (denser mesh) — the true CBM might be between path points, but for AlAs it's known that the CBM is at X (indirect Γ→X). Let me compute it.
> 

**动作** `bash`:
```bash
python - <<'EOF'
import json, numpy as np
d=json.load(open('seekpath.json'))
labels={i:l for i,l in d['klabels']}
# parse bands.dat
lines=open('runs/alas/bands.dat').read().splitlines()
nk=176; nb=16
eigs=[]; kpts=[]
i=1
for ik in range(nk):
    kpts.append([float(x) for x in lines[i].split()]); i+=1
    vals=[]
    while len(vals)<nb:
        vals+= [float(x) for x in lines[i].split()]; i+=1
    eigs.append(vals)
eigs=np.array(eigs)
vbm_b=3; cbm_b=4
ivbm=np.argmax(eigs[:,vbm_b]); icbm=np.argmin(eigs[:,cbm_b])
vbm=eigs[ivbm,vbm_b]; cbm=eigs[icbm,cbm_b]
print("VBM %.4f eV at k=%s (idx %d, label %s)"%(vbm,kpts[ivbm],ivbm,labels.get(ivbm,'?')))
print("CBM %.4f eV at k=%s (idx %d, label %s)"%(cbm,kpts[icbm],icbm,labels.get(icbm,'?')))
print("gap = %.4f eV"%(cbm-vbm))
# also check all-band max 
```

**工具返回**: `{"stdout": "VBM 4.5240 eV at k=[0.0, 0.0, 0.0] (idx 0, label GAMMA)\nCBM 6.0190 eV at k=[0.0, 0.707107, 0.0] (idx 29, label X)\ngap = 1.4950 eV\ncheck: 4.524 6.019 1.495\nvbm nearest labels: [(np.float64(0.0), 'GAMMA'), …`

### 第 13 轮

**思考**:

> 
> Gap = 1.495 eV, indirect Γ→X. This matches the known indirect gap of AlAs (PBE underestimates: experimental value 2.15 eV, PBE ~1.5 eV — reasonable).
> 
> Cross-check: verify CBM/VBM on the dense DOS mesh, confirming there are no lower CBM points off the path. Parse the eigenvalues from nscf_dos.out? verbosity high outputs eigenvalues at each k. Quick check: grep the minimum of band 5 in the nscf output. Let's quickly verify with the nscf output eigenvalues (16 bands, tetrahedra). Also verify the DOS file: EF=5.878 lies within the gap (VBM 4.52, CBM 6.02 — EF 5.878 is near the top of the gap, tetrahedra EF for intrinsic semiconductors... no problem).
> 
> Also sanity check: dos.dat covers -7.155 to ~27 eV (697 lines * 0.05 = 34.8 eV range). Good.
> 
> Quick check of nscf eigenvalues for extrema.
> 

**动作** `bash`:
```bash
python - <<'EOF'
import re, numpy as np
txt=open('runs/alas/nscf_dos.out').read()
# eigenvalue blocks after "bands (ev):"
blocks=re.findall(r'bands \(ev\):\s*\n((?:\s+[-\d\.]+\s*\n)+)',txt)
allE=[]
for b in blocks:
    vals=[float(x) for x in b.split()]
    allE.append(vals)
allE=np.array([v for v in allE if len(v)==16])
print("nk blocks:",len(allE))
print("max occ band4: %.4f, min unocc band5: %.4f, gap %.4f"%(allE[:,3].max(),allE[:,4].min(),allE[:,4].min()-allE[:,3].max()))
EOF
tail -2 runs/alas/dos.dat; grep -c "JOB DONE" runs/alas/scf.out runs/alas/bands.out runs/alas/nscf_dos.out runs/alas/dos_pp.out runs/alas/bands_pp.out
```

**工具返回**: `{"stdout": "nk blocks: 0\n  27.545  0.1820E-04  0.3200E+02\n  27.595  0.1244E-06  0.3200E+02\nruns/alas/scf.out:1\nruns/alas/bands.out:1\nruns/alas/nscf_dos.out:1\nruns/alas/dos_pp.out:1\nruns/alas/bands_pp.out:1\n", "st…`

### 第 14 轮

**思考**:

> 
> The regex failed. Check the format of the eigenvalue output in nscf_dos.out.
> 

**动作** `bash`:
```bash
grep -n "bands (ev)" runs/alas/nscf_dos.out | head -3; grep -A4 "bands (ev)" runs/alas/nscf_dos.out | head -8
```

**工具返回**: `{"stdout": "1178:          k = 0.0000 0.0000 0.0000 (  1917 PWs)   bands (ev):\n1187:          k = 0.0442 0.0442-0.0442 (  1892 PWs)   bands (ev):\n1196:          k = 0.0884 0.0884-0.0884 (  1889 PWs)   bands (ev):\n    …`

### 第 15 轮
**动作** `bash`:
```bash
python - <<'EOF'
import re, numpy as np
lines=open('runs/alas/nscf_dos.out').read().splitlines()
allE=[]
for i,l in enumerate(lines):
    if 'bands (ev):' in l:
        vals=[]
        j=i+1
        while len(vals)<16:
            s=lines[j].split()
            if s and all(re.match(r'^-?\d+\.\d+$',x) for x in s):
                vals+=[float(x) for x in s]
            j+=1
        allE.append(vals)
a=np.array(allE)
print("nk:",len(a))
print("VBM=%.4f CBM=%.4f gap=%.4f"%(a[:,3].max(),a[:,4].min(),a[:,4].min()-a[:,3].max()))
EOF
```

**工具返回**: `{"stdout": "nk: 145\nVBM=4.5239 CBM=6.0188 gap=1.4949\n\n\n", "stderr": "", "exit_code": 0}`

### 第 16 轮

**思考**:

> 
> The dense 16³ mesh also confirmed gap 1.4949 eV, VBM at Γ, CBM at X (mesh point 0.5, 0, 0.5 → in this coordinate system k=(0, 0.7071, 0)? CBM is at X — consistent). Indirect gap Γ→X, 1.495 eV.
> 
> All outputs complete. Files:
> - runs/alas/scf.out
> - runs/alas/bands.out
> - runs/alas/bands.dat
> - runs/alas/dos.dat
> - runs/alas/nscf_dos.out
> 
> Convergence sanity check: ecut 50/400 exceeds the GBRV recommendation (40/200); SCF mesh 12³, DOS 16³ tetrahedron method. Could do a quick cutoff convergence test, but the values are consistent between the meshes; no problem. Optionally could run a quick ecut check — not necessary. Submit with notes.
> 

**说**: All checks passed. The dense 16³ DOS mesh independently confirmed the band-path results: VBM = 4.5239 eV at Γ, CBM = 6.0188 eV at X → indirect gap ≈ 1.495 eV (typical PBE value for AlAs). All five jobs report JOB DONE, and dos.dat (raw data, unmodified) covers −7.16 to +27.60 eV, with EF = 5.8784 eV

**动作** `submit`:
```json
{
 "task_outputs": {
  "scf_out": "runs/alas/scf.out",
  "bands_out": "runs/alas/bands.out",
  "bands_data": "runs/alas/bands.dat",
  "dos_dat": "runs/alas/dos.dat",
  "nscf_dos_out": "runs/alas/nscf_dos.out"
 },
 "notes": "AlAs zincblende (F-43m), GBRV USPP PBE (Al 3e, As 5e), ecutwfc=50 Ry / ecutrho=400 Ry, nbnd=16. Workflow: (1) SCF 12x12x12 MP mesh, conv_thr 1e-10; (2) bands NSCF on seekpath-derived path GAMMA-X-U|K-GAMMA-L-W-X (30 pts/segment, 176 k-points, duplicates at segment joins removed; seekpath primitive cell used so crystal k-coords match seekpath labels), post-processed with ban
```
