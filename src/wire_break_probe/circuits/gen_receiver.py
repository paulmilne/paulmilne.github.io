R = 7  # rail y
def stage(bx, q, n):
    Q, Rb1, Rb2, Re1, Re2, Ce, L, Ct, Rd = n
    return rf"""
  % ===== stage {Q} =====
  \draw ({bx+0.8},3.6) node[npn, anchor=B](Q{q}){{}};
  \node[font=\footnotesize, anchor=west] at ($(Q{q}.B)+(0.85,0.0)$) {{${Q}$}};
  \node[font=\scriptsize, anchor=west] at ($(Q{q}.B)+(0.85,-0.35)$) {{BC549C}};
  \draw ({bx},3.6) coordinate (B{q}) -- (Q{q}.B);
  \draw (B{q}) to[R, l={{${Rb1}$\\ \SI{{33}}{{k\ohm}}}}, align=center] ({bx},{R}) node[circ]{{}};
  \draw (B{q}) node[circ]{{}} to[R, l_={{${Rb2}$\\ \SI{{10}}{{k\ohm}}}}, align=center] ({bx},0) node[circ]{{}};
  \draw (Q{q}.E) to[R, l={{${Re1}$ \SI{{47}}{{\ohm}}}}] ($(Q{q}.E)+(0,-1.2)$) coordinate (E{q});
  \draw (E{q} |- 0,0) node[circ]{{}} to[R, l={{${Re2}$\\ \SI{{1}}{{k\ohm}}}}, align=center] (E{q});
  \draw (E{q}) node[circ]{{}} -- ++(1.4,0) coordinate (EC{q});
  \draw (EC{q} |- 0,0) node[circ]{{}} to[C, l_={{${Ce}$\\ \SI{{100}}{{nF}}}}, align=center] (EC{q});
  \draw (Q{q}.C) -- ($(Q{q}.C |- 0,4.9)$) coordinate (C{q});
  \draw (C{q}) to[L, l_={{${L}$\\ \SI{{220}}{{\micro H}}}}, align=center] (C{q} |- 0,{R}) node[circ]{{}};
  \draw (C{q}) node[circ]{{}} -- ++(1.8,0) coordinate (CT{q});
  \draw (CT{q}) node[circ]{{}} to[C, l_={{${Ct}$\\ \SI{{470}}{{pF}}}}, align=center] (CT{q} |- 0,{R}) node[circ]{{}};
  \draw (CT{q}) -- ++(1.8,0) coordinate (RD{q});
  \draw (RD{q}) to[R, l_={{${Rd}$\\ \SI{{1.8}}{{k\ohm}}}}, align=center] (RD{q} |- 0,{R}) node[circ]{{}};
"""
tex = rf"""\documentclass[border=6pt]{{standalone}}
\usepackage[siunitx,american]{{circuitikz}}
\usetikzlibrary{{calc}}
\begin{{document}}
\begin{{circuitikz}}[line width=0.6pt, font=\small]
  \draw (-1.6,{R}) -- (31.0,{R}) node[right, align=left]{{$+5$\,V$_\mathrm{{R}}$}};
  \draw (-1.6,0) -- (31.0,0) node[right]{{0\,V}};
  % ===== probe pen =====
  \draw[dashed, gray] (-2.4,-0.6) rectangle (6.4,{R+0.7});
  \node[gray, font=\footnotesize, anchor=north west] at (-2.35,{R+0.65}) {{probe pen}};
  \draw (-1.6,{R}) -- (-1.6,{R});
  \draw (-2.0,4.6) node[ocirc]{{}} node[above]{{tip}} to[R, l={{$R_5$ \SI{{10}}{{k\ohm}}}}] (1.0,4.6) coordinate (G);
  \draw (1.0,0) node[circ]{{}} to[R, l={{$R_6$\\ \SI{{10}}{{M\ohm}}}}, align=center] (G) node[circ]{{}};
  \draw (G) -- (2.3,4.6) coordinate (GD) -- (3.5,4.6) coordinate (GD2);
  \draw (GD) node[circ]{{}} to[D, l_={{$D_2$}}] (2.3,0) node[circ]{{}};
  \draw (3.5,0) node[circ]{{}} to[D, l_={{$D_3$}}] (GD2);
  \node[font=\scriptsize] at (2.9,0.35) {{1N4148}};
  \draw (GD2) node[circ]{{}} -- (4.3,4.6) node[njfet, anchor=G](J1){{}};
  \node[font=\footnotesize, anchor=east] at ($(J1.G)+(-0.05,0.75)$) {{$Q_1$ J113}};
  \draw (J1.D) -- (J1.D |- 0,{R}) node[circ]{{}};
  \draw (5.9,{R-2.5}) node[ground]{{}} to[C, l_={{$C_7$\\ \SI{{100}}{{nF}}}}, align=center] (5.9,{R}) node[circ]{{}};
  \draw (J1.S) -- (J1.S |- 0,3.6) coordinate (S);
  \draw (S |- 0,0) node[circ]{{}} to[R, l={{$R_7$\\ \SI{{1}}{{k\ohm}}}}, align=center] (S);
  \draw (S) node[circ]{{}} -- (6.8,3.6) to[C, l={{$C_8$ \SI{{10}}{{nF}}}}] (8.4,3.6);
  \node[gray, font=\scriptsize, align=center] at (7.9,{R+0.45}) {{3-core screened lead}};
  \draw[gray, line width=3pt, opacity=0.3] (6.65,-0.3) -- (6.65,{R+0.25});
"""
tex += stage(9.0, 2, ['Q_2','R_8','R_9','R_{10}','R_{11}','C_9','L_1','C_{10}','R_{12}'])
tex += r"""
  \draw (8.4,3.6) -- (B2);
  % ===== sensitivity pot =====
  \draw (RD2) node[circ]{} -- ++(0.5,0) to[C, l={$C_{11}$ \SI{10}{nF}}] ++(1.8,0) coordinate (PT);
  \draw (PT) to[pR, n=VR, l_={$VR_1$\\ \SI{10}{k\ohm} log}, align=center] (PT |- 0,0) node[circ]{};
  \node[font=\scriptsize] at ($(VR.wiper)+(0.0,-1.35)$) {sensitivity};
  \draw (VR.wiper) -- ++(0.6,0) to[C, l={$C_{12}$ \SI{10}{nF}}] ++(1.8,0) coordinate (W2);
"""
tex += stage(21.0, 3, ['Q_3','R_{13}','R_{14}','R_{15}','R_{16}','C_{13}','L_2','C_{14}','R_{17}'])
tex += r"""
  \draw (W2) -- (W2 |- B3) -- (B3);
  % ===== voltage-doubler detector =====
  \draw (RD3) node[circ]{} -- ++(0.5,0) to[C, l={$C_{15}$ \SI{10}{nF}}] ++(1.8,0) coordinate (DA);
  \draw (DA |- 0,0) node[circ]{} to[D*, l={$D_4$}] (DA) node[circ]{};
  \draw (DA) to[D*, l={$D_5$}] ++(1.8,0) coordinate (DET);
  \node[font=\scriptsize] at ($(DA)+(0.9,-0.6)$) {BAT85};
  \draw (DET |- 0,0) node[circ]{} to[C, l_={$C_{16}$\\ \SI{10}{nF}}, align=center] (DET) node[circ]{};
  \draw (DET) -- ++(1.5,0) coordinate (DR);
  \draw (DR |- 0,0) node[circ]{} to[R, l_={$R_{18}$\\ \SI{1}{M\ohm}}, align=center] (DR) node[circ]{};
  \draw (DR) -- ++(0.9,0) node[ocirc]{} node[above]{DET};
\end{circuitikz}
\end{document}
"""
open('receiver.tex','w').write(tex)
