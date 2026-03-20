import re
import textwrap
import sys

#original code from https://codemia.io/knowledge-hub/path/algorithm_for_re-wrapping_hard-wrapped_text
# i rewrote the code to better understand it. And i also found a bug in formatting bullet points that i fixed.

# match bullets like -, *, +, or numbers
bul_re = re.compile(r"^\s*(?:[-*+]|[0-9]+\.)\s+")


def is_code(blk: str) -> bool:
    # check if any line starts with 4 spaces or a tab
    for ln in blk.splitlines():
        if ln.startswith("    ") or ln.startswith("\t"):
            return True
    return False


def is_list(blk: str) -> bool:
    # find the first non-empty line and check if it's a bullet
    for ln in blk.splitlines():
        if ln.strip():
            return bool(bul_re.match(ln))
    return False


def norm_prose(blk: str) -> str:
    # strip newlines and stitch words together
    res = []
    for raw in blk.splitlines():
        ln = raw.strip()
        if not ln:
            continue
            
        # fix words split by hyphens
        if res and res[-1].endswith("-"):
            res[-1] = res[-1][:-1] + ln
        else:
            res.append(ln)
            
    return " ".join(res)


def rewrap(blk: str, w: int) -> str:
    # leave preformatted code alone
    if is_code(blk):
        return blk

    # handle bullet points
    if is_list(blk):
        items = []
        cur = []
        
        # group broken lines into single list items
        for raw in blk.splitlines():
            ln = raw.strip()
            if not ln:
                continue
                
            if bul_re.match(ln):
                if cur:
                    items.append(" ".join(cur))
                cur = [ln]
            else:
                # handle hyphens inside list items too
                if cur and cur[-1].endswith("-"):
                    cur[-1] = cur[-1][:-1] + ln
                else:
                    cur.append(ln)
                    
        if cur:
            items.append(" ".join(cur))

        # wrap each item and indent the wrapped lines
        out = []
        for item in items:
            out.append(textwrap.fill(item, width=w, subsequent_indent="  "))
            
        return "\n".join(out)

    # fallback for normal text
    txt = norm_prose(blk)
    return textwrap.fill(txt, width=w)


def flow_text(txt: str, w: int = 72) -> str:
    # chunk the document by double newlines
    chunks = re.split(r"\n\s*\n", txt.strip())
    
    out = []
    for c in chunks:
        out.append(rewrap(c, w))
        
    return "\n\n".join(out)


if __name__ == "__main__":
    with open("example.txt", "r") as f:
        txt = f.read()
        
    with open("out.txt", "w") as f:
        f.write(flow_text(txt, int(sys.argv[1])))
