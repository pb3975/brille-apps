# Security

Please don't open a public issue for a hole. Use "Report a vulnerability" under the Security tab of this repository. Only the newest release gets repairs.

The apps read files that others may have made, and that can be made to do harm: documents, sheets, pictures and molecules, as `.docx`, `.xlsx`, `.csv`, `.md`, `.png`, `.pdb`, `.cif` and others. What comes from the desktop, such as the clipboard, is read by [Brille](https://github.com/pb3975/brille/blob/main/SECURITY.md).

A way for one of these to run code, to read or change a file that nobody chose, or to get an app's data out is what matters most. A file that makes an app panic, hang or take all memory is a bug too. Open a normal issue for that.

Rattle's prover checks all code here for memory safety, and [What is proved](https://github.com/pb3975/brille/blob/main/docs/proofs.md) says what that covers. Rattle itself is a research preview that isn't security audited, and has known holes. If you find a hole in it all the same, something that we take on trust is wrong, most likely in Rattle. Then please tell [its makers](https://github.com/anthropics/rattle) as well. Programs from `brille/tools/build.sh` aren't checked, so try it with one that Bazel made, or with one from a release.
