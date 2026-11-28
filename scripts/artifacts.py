"""Original pixel props for the terminal and quest journal."""

PROPS = {
    "sword": """
<path fill="#211b2c" d="M15 0h7v18h-3v3h2v3H8v-3h3v-3h1V3h3zM12 24h5v7h-5z"/>
<path fill="#82758c" d="M15 2h5v16h-2v3h-5V5h2z"/>
<path fill="#ddd2da" d="M16 2h4v16h-2v2h-2z"/>
<path fill="#b0677e" d="M9 21h11v2H9zM13 27h3v2h-3z"/>
<path fill="#cfbaac" d="M13 24h3v2h-3zM12 29h5v1h-5z"/>""",
    "carabiner": """
<path fill="#221c2b" d="M8 1h10v3h4v13h-2v4h-4v3H6v-3H2V9h2V5h4z"/>
<path fill="#be8198" d="M9 3h8v3h3v10h-2v4h-4v2H7v-3H4V10h2V6h3zM9 7v3H7v7h2v2h4v-2h3v-3h1V8h-3V7z" fill-rule="evenodd"/>
<path fill="#ead8c2" d="M16 8h3v8h-3zM13 17h4v3h-4z"/>""",
    "manga": """
<path fill="#211b2c" d="M3 1h19v19h-2v3H2V3h1z"/>
<path fill="#edd8c1" d="M4 19h16v2H4z"/>
<path fill="#985474" d="M4 3h16v15H4z"/>
<path fill="#e2b9a1" d="M7 5h10v2H7zM7 9h10v6H7z"/>
<path fill="#3b2946" d="M8 13h2v-2h3v1h3v2H8z"/>""",
    "guitar": """
<path fill="#251b2b" d="M16 0h7v6h-3v5h-3v5h1v6h-3v3H5v-3H2v-8h3v-3h6v2h2V7h2z"/>
<path fill="#c36d8f" d="M5 14h3v-2h3v3h4v2h2v4h-3v2H6v-2H4v-5h1z"/>
<path fill="#e2b9a1" d="M16 6h3v4h-3v5h-2v4H9v-2h3v-3h2v-4h2zM17 2h4v4h-4z"/>
<path fill="#f1d6be" d="M7 20h5v1H7z"/>""",
    "camera": """
<path fill="#211b2c" d="M2 6h5V3h9v3h6v14H2z"/>
<path fill="#a98bb8" d="M4 8h5V5h5v3h6v10H4z"/>
<path fill="#ead2b8" d="M6 9h3v2H6zM17 9h2v2h-2z"/>
<path fill="#3e2d53" d="M9 10h6v2h2v4h-2v2H9v-2H7v-4h2z"/>
<path fill="#d286a6" d="M10 12h4v4h-4z"/>""",
    "monitor": """
<path fill="#272030" d="M1 3h22v16h-7v2h4v2H4v-2h4v-2H1z"/>
<path fill="#a98bb8" d="M3 5h18v12H3z"/>
<path fill="#41304d" d="M5 7h14v8H5z"/>
<path fill="none" stroke="#ff9ead" d="M5 12h4v-2h2v4h2v-3h2v1h4"/>
<path fill="#d9bfc9" d="M7 18h10v2H7z"/>""",
    "robot": """
<path fill="#715680" d="M2 8h15v3h2v9h-3v4H4v-4H1v-9h1z"/>
<path fill="#cbb4d9" d="M4 9h11v9H4zM9 5h2v4H9zM6 19h8v3H6z"/>
<path fill="#ec899e" d="M8 3h4v3H8z"/>
<path fill="#362c45" d="M6 12h2v2H6zM11 12h2v2h-2zM8 15h3v1H8z"/>
<path fill="#cbb4d9" d="M17 15h4v-2h3v2h-2v2h-5z"/>
<path fill="#382c47" stroke="#b194be" d="M24.5 4.5h18v18h-18zM30.5 5v17m6-17v17M25 10.5h17m-17 6h17"/>
<path fill="none" stroke="#ef8da3" d="m26 6 3 3m0-3-3 3m6 6 3-3m-3 0 3 3m3 3 3 3m0-3-3 3"/>
<path fill="#d9c8e1" fill-rule="evenodd" d="M38 6h3v3h-3zM39 7v1h1V7zM26 18h3v3h-3zM27 19v1h1v-1z"/>""",
}


def prop(name, x, y, scale=1, rotate=0):
    return (
        f'<g transform="translate({x} {y}) rotate({rotate}) scale({scale})" '
        f'shape-rendering="crispEdges">{PROPS[name]}</g>'
    )
