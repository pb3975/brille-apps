# Helix

A real-time 3D molecule viewer built with Brille in Rattle. Every frame is computed on the CPU by a memory-safe, multi-threaded ray-intersection renderer with a depth buffer, screen-space ambient occlusion, and depth cueing. A still picture has 2x2 supersampled antialiasing. In a large window, over 2.4 million pixels, that takes a few more frames and then replaces the first picture.

![Helix](helix.png)

## Build and run

```sh
brille/tools/build.sh --o3 helix
build/o3/helix [FILE.pdb|FILE.cif|FILE.xyz|FILE.sdf|FILE.mol]
```

Run tests with `brille/tools/test.sh helix`. Use `--scenes` to list built-in scenes (including `dna`, `dna-ribbon`, `protein`, `caffeine`, `spacefill`, `sticks`, `buckyball`, `bench5k`, and `bench50k`) and `--bench 5` to measure frame times.

## What it does

- **Render styles:** Ball & Stick (`1`), Space Filling (`2`), Sticks (`3`), and Ribbon/Tube (`4`) for protein backbones (alpha helices, beta-sheet arrows, coils) and DNA duplexes with base-pair rungs.
- **Coloring:** Element (CPK), Chain, Residue, or Along Chain spectrum (`C` to cycle).
- **Navigation:** Drag to turn with arcball momentum, right- or middle-drag (or `Shift` + drag) to pan, scroll wheel to zoom toward the pointer, double-click an atom to center on it, `Space` for slow auto-spin, and `R` to reset. Arrow keys / `WASD`, `Shift` + arrows, and `+` / `-` do the same from the keyboard, but these two zoom at the middle.
- **Picking and measuring:** Hover any atom to inspect its element, residue, chain, and coordinates. Click 2, 3, or 4 atoms to measure a distance (in Angstroms), angle, or torsion directly in the 3D view (`Esc` to clear).
- **Built-in library and DNA builder:** Includes 18 built-in small molecules, crystals and proteins, among them crambin from its crystal structure (PDB 1CRN), and a live B-DNA generator from an `A/T/G/C` sequence of 2 to 80 bases.
- **Files and export:** Open `.pdb`, `.cif` (mmCIF, the format of the Protein Data Bank), `.xyz`, `.sdf`, or `.mol` files with `Open` (`Ctrl+O`) or from the command line, with automatic covalent bond perception when bonds are omitted. Export high-resolution antialiased PNGs at any chosen size with `Export` (`Ctrl+E`).
- **Panels:** Filter samples (`/`), inspect formula, molar mass, atom/bond counts, chains, and sequence, highlight or hide individual elements from the legend (`H` toggles hydrogens), and hide panels with `[`, `]`, or `F`.

## What it doesn't do

- Formula and mass count the atoms that are there. Most files of proteins and DNA have no hydrogens, and nor do the built-in ones, so the real mass is higher. The panel then says "no H".
- While a molecule turns, it is drawn coarser: with one sample for each pixel, or one for each 2x2 pixels if the view has more than 1.1 million, or 400,000 with more than 14,000 atoms. Above 25,000 atoms it also has no shade between atoms then. The scene `finest50k`, which the film uses, turns in the quality of an export. A frame of its 50,000 atoms then takes about seven times as long, at 1280x720 and 2x on 4 cores of a Ryzen 9 9955HX.
- Helices and strands are only those that a file names. If it names none, as PDB files of predicted models often don't, the ribbon is a plain tube, and the panel says so. A helix of polyproline, as in collagen, is drawn as a tube too.
- In old PDB files that name no elements, a ligand's atom can be misread, such as `HO1` as holmium.
- Of a file with several models, molecules or steps, only the first is shown, and the panel says "Model 1 of 10". Of a residue in several places, as in many crystals, only the first place in the file is shown, and nothing says so.
- Of the files, only SDF and MOL bring double bonds. PDB and mmCIF files list some bonds and XYZ files none; the rest are guessed from distances, and all of them are drawn as single ones. The guess works for proteins, metals and salts, but boron cages lose some.
- Charges aren't shown.
- A file with more than 32 MB or 200,000 atoms isn't opened, nor is the CIF of a small crystal, which gives places in its cell, or a MOL file of version V3000.
- Changed nucleotides show as `N` in the sequence.

Google's Gemini Neon wrote the first version, and six of ten of today's lines are from it. The rest is by Claude.
