# Helix

A real-time 3D molecule viewer built with Brille in Rattle. Every frame is computed on the CPU by a memory-safe, multi-threaded ray-intersection renderer with a depth buffer, screen-space ambient occlusion, and depth cueing. A still picture has 2x2 supersampled antialiasing. In a large window, over 2.4 million pixels, that takes a few more frames and then replaces the first picture.

![Helix](helix.png)

## Build and run

```sh
brille/tools/build.sh --o3 helix
build/o3/helix [FILE.pdb|FILE.xyz|FILE.sdf|FILE.mol]
```

Run tests with `brille/tools/test.sh helix`. Use `--scenes` to list built-in scenes (including `dna`, `dna-ribbon`, `protein`, `caffeine`, `spacefill`, `sticks`, `buckyball`, `bench5k`, and `bench50k`) and `--bench 5` to measure frame times.

## What it does

- **Render styles:** Ball & Stick (`1`), Space Filling (`2`), Sticks (`3`), and Ribbon/Tube (`4`) for protein backbones (alpha helices, beta-sheet arrows, coils) and DNA duplexes with base-pair rungs.
- **Coloring:** Element (CPK), Chain, Residue, or Along Chain spectrum (`C` to cycle).
- **Navigation:** Drag to turn with arcball momentum, right- or middle-drag (or `Shift` + drag) to pan, scroll wheel to zoom toward the pointer, double-click an atom to center on it, `Space` for slow auto-spin, and `R` to reset. Arrow keys / `WASD`, `Shift` + arrows, and `+` / `-` do the same from the keyboard, but these two zoom at the middle.
- **Picking and measuring:** Hover any atom to inspect its element, residue, chain, and coordinates. Click 2, 3, or 4 atoms to measure a distance (in Angstroms), angle, or torsion directly in the 3D view (`Esc` to clear).
- **Built-in library and DNA builder:** Includes 18 built-in small molecules, crystals and proteins, among them crambin from its crystal structure (PDB 1CRN), and a live B-DNA generator from an `A/T/G/C` sequence of 2 to 80 bases.
- **Files and export:** Open `.pdb`, `.xyz`, `.sdf`, or `.mol` files with `Open` (`Ctrl+O`) or from the command line, with automatic covalent bond perception when bonds are omitted. Export high-resolution antialiased PNGs at any chosen size with `Export` (`Ctrl+E`).
- **Panels:** Filter samples (`/`), inspect formula, molar mass, atom/bond counts, chains, and sequence, highlight or hide individual elements from the legend (`H` toggles hydrogens), and hide panels with `[`, `]`, or `F`.

## What it doesn't do

- Formula and mass count the atoms that are there. Most files of proteins and DNA have no hydrogens, and nor do the built-in ones, so the real mass is higher. The panel then says "no H".
- While a molecule turns, it is drawn coarser: with one sample for each pixel, or one for each 2x2 pixels if the view has more than 1.1 million, or 400,000 with more than 14,000 atoms. From 25,000 atoms on it also has no shade between atoms then. The scene `finest50k`, which the film uses, turns in the quality of an export, and takes many times as long for each frame.
- Helices and strands are only those that a file names. If it names none, as models from a prediction often don't, the ribbon is a plain tube, and the panel says so.
- In old PDB files that name no elements, a ligand's atom can be misread, such as `HO1` as holmium.
- Bonds are guessed from distances when a file has none. That works for proteins, metals and salts, but boron cages lose some.
- Changed nucleotides show as `N` in the sequence.
