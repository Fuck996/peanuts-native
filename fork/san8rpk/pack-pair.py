#!/usr/bin/env python3
"""Build both programs of the verified Asian SAN8R build, with one translated shader input set."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]
p=root/"scripts/pack_android.py"
s=p.read_text(encoding="utf-8")
def edit(old,new):
 global s
 if s.count(old)!=1: raise SystemExit(f"paired pack anchor changed: {old[:70]}")
 s=s.replace(old,new,1)
edit("def main():\n    ap = argparse.ArgumentParser", """def paired_pack(a, g, folder, out, shaders=None):
    peer = g.get('paired_program', '')
    if a.program or not peer:
        return
    if f'{g.title_id:016X}' != '010019D01D736000' or peer != '010019D01D736001':
        raise Error('unverified paired program')
    if a.modules or a.mod_exefs or a.mod_patches or a.mod_nro:
        raise Error('SAN8R paired program builds with code mods are not verified')
    if not pack_dump.is_direct(folder):
        raise Error('SAN8R PK needs direct NSP/XCI build mode: an ordinary NUP holds program 0 only')
    if pack_dump.program_dir(folder, 1) is None:
        raise Error('SAN8R PK program 1 is missing: import the original XCI again in direct mode')
    pg = game.load(peer)
    if dmsh_chain.inputs(g) != dmsh_chain.inputs(pg):
        raise Error('paired program shader inputs differ; do not reuse library')
    target = out / 'programs/1'
    args = [str(folder), '--program', '1', '--out', str(target), '--no-shaders', '-j', str(a.j)]
    if a.in_process: args.append('--in-process')
    if a.code_only: args.append('--code-only')
    if a.keep_code: args.append('--keep-code')
    if a.made_by: args += ['--made-by', a.made_by]
    stage('preparing the Power-Up Kit program')
    main(args)
    if a.code_only or a.no_shaders:
        return
    if shaders is None:
        raise Error('paired program cannot be completed without the verified base shader library')
    # Verified on the real Asian 1.1.3: both split shader packages byte-compare
    # equal and every map key/fact/pair is identical. The profiles intentionally
    # share the same inputs, while the stamp records the separate program ID.
    src = shaders.parent
    dst = target / 'shaders' / src.name
    dst.mkdir(parents=True, exist_ok=True)
    stage('copying the shared shaders into the Power-Up Kit build')
    tmp = dst / (VK_LIB + '.partial')
    copy_counted(shaders, tmp, 'copying shared shaders')
    os.replace(tmp, dst / VK_LIB)
    stamp = lib_stamp(src)
    if stamp.get('game') != g.id or stamp.get('inputs') != dmsh_chain.inputs(g):
        raise Error('base shader library stamp is not valid')
    write_lf(dst / dmsh_chain.STAMP, f'game\\t{pg.id}\\ninputs\\t{dmsh_chain.inputs(pg)}\\n')
    manifest = target / 'pack.tsv'
    rows = [l for l in manifest.read_text(encoding='utf-8').splitlines() if not l.startswith('shaders\\t')]
    rows.append('shaders\\t' + (dst / VK_LIB).relative_to(target).as_posix())
    tmp = target / 'pack.tsv.partial'
    write_lf(tmp, '\\n'.join(rows) + '\\n')
    os.replace(tmp, manifest)


def main(argv=None):
    ap = argparse.ArgumentParser""")
edit("    a = ap.parse_args()\n", "    a = ap.parse_args(argv)\n")
edit("        if a.code_only: print(f'done: the modules in {out} (--code-only: pack.tsv and the shaders unchanged)'); return",
"""        if a.code_only:
            paired_pack(a, g, folder, out)
            print(f'done: the modules in {out} (--code-only: pack.tsv and the shaders unchanged)')
            return""")
edit("        stage('listing the build\\'s files')\n", "        paired_pack(a, g, folder, out, shaders)\n        stage('listing the build\\'s files')\n")
# Nested program's temporary work belongs beside the base pack, not inside it.
edit("    name = f'{app:016X}-work'\n    return out.parent if out.parent.name.upper() == name.upper() else out.parent / name",
"""    name = f'{app:016X}-work'
    if out.name == '1' and out.parent.name == 'programs':
        return out.parent.parent.parent / name
    return out.parent if out.parent.name.upper() == name.upper() else out.parent / name""")
p.write_text(s,encoding="utf-8")
print("Paired direct packer installed")
