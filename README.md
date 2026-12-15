# Radiology Physics Simulator

An interactive teaching app that shows how acquisition parameters change MRI, CT, X-ray and ultrasound images. Every image is recalculated live in the browser from real anatomy, so a change to TR, kVp, mAs or any other setting shows its effect immediately.

## Modalities

**MRI.** Two simulators, Brain and Abdomen, shown in the MRI tab (each is also a standalone page under `mri/`).
- Brain: the ICBM 152 head. Sequences SE, FSE, IR (FLAIR, STIR, PSIR), GRE, DWI with ADC maps and gradient direction, and mDixon (water, fat, in-phase, opposed-phase).
- Abdomen: built from a real labelled CT, with MR contrast simulated per organ. Includes in-phase/opposed-phase, contrast phases (arterial, portal venous, delayed), liver lesions (cyst, hemangioma, HCC, metastases), fatty liver, iron overload and respiratory motion/triggering.
- Both: k-space viewer with partial Fourier, undersampling, missing data, RF zipper and broadband noise, and spikes. Susceptibility (microbleeds, metal, air/gas), a spin-physics module (spin phases and net magnetization), zoomable relaxation and diffusion plots, a tissue signal table, and their own quiz modes.

**CT.** Chest (contrast) and head (non-contrast) from real patient CTs, reconstructed live: polychromatic projections → photon noise → filtered backprojection.
- Parameters: kVp, mAs, pitch, slice thickness, kernel, FBP or iterative, number of views, display FOV, beam-hardening mode.
- Artifacts: metal streaks, ring, motion, view aliasing, photon starvation.
- Readouts: window presets, HU and ROI mean ± SD on hover, sinogram viewer, CT numbers vs kVp, CTDIvol, DLP and effective dose.

**X-ray.** Chest PA, AP portable and lateral, projected through the chest CT with divergent-beam magnification.
- Parameters: kVp, mAs, SID, focal spot, grid, collimation, patient motion, pacemaker.
- Image receptor: digital processing or screen-film.
- Readouts: exposure index and deviation index, entrance dose, effective dose, spectrum plot, scatter and magnification.

**Ultrasound.** A B-mode simulation computed from tissue acoustic properties (backscatter, attenuation, impedance) with speckle, a depth-dependent beam profile and interface reflections.
- Scenes: QA phantom, abdomen (right upper quadrant) and carotid (long axis).
- Parameters: linear or curvilinear probe, frequency, depth, focus, focal zones, gain, 8-band TGC, dynamic range, output power, harmonics, spatial compounding.
- Color Doppler: PRF, steering and color gain, showing angle dependence and aliasing.
- Elastography: strain (relative, with the blue–green–red cyst artifact) and shear wave (kPa and m/s in a movable ROI, with a liver-fibrosis option).
- 3D sweep: move the scan plane in elevation, or play a cine sweep, to see structures change across the volume.
- Artifacts that come out of the physics: shadowing, enhancement, reverberation, mirror image, edge shadows.

**Quiz mode** works in every modality. CT, X-ray and ultrasound use the header Quiz button (identify the image with controls hidden, hands-on challenges with live checklists, physics multiple choice). The MRI simulators have their own Quiz mode button inside each page (name the sequence, challenges, physics, artifacts).

## Running it

It is a static site with no build step. The page loads its data files with `fetch`, so serve the folder over HTTP rather than opening `index.html` directly:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. Any static host works (GitHub Pages, Netlify, etc.).

### Single-file offline version

`tools/build_standalone.py` builds one self-contained HTML file (about 19 MB) with every script, anatomy dataset and both MRI simulators embedded. It opens directly from disk (double-click) and works without internet:

```bash
python3 tools/build_standalone.py
```

The output goes to `dist/radiology-physics-simulator.html`; `dist/` is not committed.

## Files

| File | What it is |
|---|---|
| `index.html` | Page shell, styles, modality switcher and the MRI tab |
| `mri/brain/index.html`, `mri/brain/brain.b64.txt` | Brain MRI simulator and its anatomy (ICBM 152) |
| `mri/abdomen/index.html`, `mri/abdomen/abd.b64.txt` | Abdominal MRI simulator and its anatomy (TotalSegmentator test CT) |
| `mri/abdomen/LICENSE-TotalSegmentator.txt` | Apache-2.0 licence for the abdominal source data |
| `ctxr.js` | CT and X-ray simulators |
| `us.js` | Ultrasound simulator |
| `quiz2.js` | Quiz mode for CT, X-ray and ultrasound |
| `chest_ct.json`, `chest_ct.b64.txt` | Chest CT in HU (int16), 1.64 × 1.64 × 2 mm |
| `head_ct.json`, `head_ct.b64.txt` | Head CT in HU (int16), 0.86 × 0.86 × 2.5 mm |
| `tools/build_standalone.py` | Builds the single-file offline version (`dist/radiology-physics-simulator.html`) |
| `tools/build_ct.py` | Builds the CT volumes from the source DICOM series (removes the table, denoises, downsamples) |

The `.b64.txt` files hold base64-encoded compressed data (gzip for the CT volumes, zlib for the MRI anatomy). Base64 is used so the files can be served by hosts that refuse binary or archive types.

## Rebuilding the data

```bash
pip install -r tools/requirements.txt
```

The MRI anatomy files in `mri/` come prebuilt from the MRI simulator project; there is no build script for them here.

CT data (NCI Imaging Data Commons):

```bash
python -c "from idc_index import IDCClient; IDCClient().download_from_selection(seriesInstanceUID=['61.7.165782612538761479349524122796947298715','1.3.6.1.4.1.14519.5.2.1.1620.1226.263763416609144989966623786783'], downloadDir='data_raw', dirTemplate='%PatientID')"
```

```bash
python tools/build_ct.py data_raw/MED_LYMPH_054 data_raw/EAY131-368292 .
```

## Data sources and credits

- **Brain MRI anatomy:** ICBM 152 Nonlinear Symmetric 2009a template (Fonov et al., NeuroImage 2009 and 2011), with tissue fractions estimated by linear unmixing of the T1, T2 and PD images. Copyright (C) 1993–2004 Louis Collins, McConnell Brain Imaging Centre, Montreal Neurological Institute, McGill University. Permission to use, copy, modify, and distribute this software and its documentation for any purpose and without fee is hereby granted, provided that the above copyright notice appear in all copies. The authors and McGill University make no representations about the suitability of this software for any purpose. It is provided "as is" without express or implied warranty.
- **Abdominal MRI anatomy:** an adult abdominal CT with automatic organ segmentation from the TotalSegmentator test files (Wasserthal J et al., "TotalSegmentator: Robust Segmentation of 104 Anatomic Structures in CT Images", Radiology: Artificial Intelligence 2023). Apache License 2.0; see `mri/abdomen/LICENSE-TotalSegmentator.txt`. All MR signal, contrast uptake and lesions are simulated.
- **Chest CT:** The Cancer Imaging Archive, CT Lymph Nodes collection, case MED_LYMPH_054 (Roth HR et al., MICCAI 2014; Seff A et al., MICCAI 2015; doi:10.7937/K9/TCIA.2015.AQIIDCNM). CC BY 3.0.
- **Head CT:** The Cancer Imaging Archive, NCI-MATCH EAY131 collection, case EAY131-368292. CC BY 4.0.
- TCIA: Clark K et al., "The Cancer Imaging Archive (TCIA): Maintaining and Operating a Public Information Repository", J Digit Imaging 2013. Data accessed through the NCI Imaging Data Commons.

The CT data was downsampled, denoised and stripped of the scanner table. Lesions, implants and the ultrasound scenes are simulated.

## Limitations

This app is a teaching model, not a scanner simulation.
- **MRI:** uses closed-form signal equations per tissue. EPI distortion, eddy currents, full diffusion tensors, coil sensitivity, B1 inhomogeneity, flow, magnetization transfer and true slice profiles are not modeled; the abdomen covers a 90 mm slab.
- **CT:** uses a parallel beam, and "iterative" is an edge-preserving denoising stand-in.
- **X-ray:** scatter is an analytic approximation. The chest CT patient had their arms raised.
- **Ultrasound:** 2D only, with schematic anatomy. No side lobes, speed-of-sound errors, pulsatile flow or spectral Doppler.
- **Dose:** values are typical figures for illustration.

For education only. Not for clinical use.
