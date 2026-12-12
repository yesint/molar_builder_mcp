# Glycan attachments and condensed IUPAC

Use one `[[protein.ptms]]` entry for each attachment. Set `type = "glycosylation"` and supply the merged protein's zero-based `residue`. For an N-linked glycan on ASN ND2, the protein-bound sugar must be beta-GlcNAc. SER OG and THR OG1 support O-linked glycans with either anomer.

```toml
[[protein.ptms]]
residue = 21
type = "glycosylation"
root_anomer = "b"
iupac = """
Man(a1-3)[Man(a1-6)]
Man(b1-4)GlcNAc(b1-4)GlcNAc
"""

[[protein.ptms]]
residue = 63
type = "glycosylation"
root_anomer = "a"
iupac = "Gal(b1-3)GalNAc"
```

Read the condensed IUPAC string from its rightmost, protein-bound sugar. In `Gal(b1-3)GalNAc`, beta-galactose C1 bonds to position 3 of GalNAc. Square brackets enclose branches attached to the following parent. The parser ignores whitespace. End the string with the root sugar name and specify the protein bond separately with `root_anomer = "a"` for alpha or `"b"` for beta (default). Earlier open reducing-end suffixes must agree with the explicit anomer. If both glycan fields are absent, the service adds a single beta-GlcNAc.

The CHARMM library supports Glc, Man, Gal, Alt, All, Gul, Ido, Tal, Xyl, Fuc, Rha, GlcA, IdoA, GlcNAc and GalNAc. Ordinary linkages use donor C1 and acceptor position 2, 3, 4 or 6 where a free hydroxyl and a matching patch exist. Neu5Ac uses alpha C2 with a compatible position 3 or 6, or position 8 or 9 on another Neu5Ac. Neu5Ac cannot be the protein-bound sugar. Each acceptor can be used once. Specify one connected tree with explicit stereochemistry and positions. Cycles, repeats, ambiguous linkages and unsupported substitutions fail validation.

To check the notation separately, POST JSON such as `{"site":"ASN","iupac":"GlcNAc","root_anomer":"b"}` to `/api/glycan`. The response includes the normalized sequence, sugar nodes, available acceptor positions and a diagram.
