from pathlib import Path
p=Path(__file__).resolve().parent/'main.tex'
s=p.read_text()

# Accurate, simulation-scoped title.
s=s.replace(
 r'\title{Shared-Drive Co-Design and Traction-Constrained Control of an Inclined Photovoltaic Cleaning Robot}',
 r'\title{Shared-Drive Co-Design and Simulation-Based Motion Control of an Inclined Photovoltaic Cleaning Robot}'
)

# Make the baseline and selected design explicit in the parameter table.
s=s.replace(
 r'''\begin{tabular}{@{}lll@{}}\toprule
Quantity & Design value & Study range\\\midrule
Robot mass $m$ & 28.01 kg & fixed\\
Wheel radius $r$ & 30 mm & fixed\\
Gear stages $G_1,G_2$ & 5, 6 & $G_2$ also 7\\
Total reduction $G$ & 30:1 & 30:1, 35:1\\
Transmission efficiency $\eta$ & 0.85 & fixed\\
Design factor $S$ & 2.25 & fixed\\
Panel incline $\alpha$ & $25^\circ$ & 0--25$^\circ$\\
Friction $\mu$ & 0.95 & 0.8--1.0\\
Driven-load fraction $\beta$ & 0.85 & 0.75--0.90\\
External resistance $R_e$ & 15 N & 10--25 N\\
Internal resistance $R_i$ & 5 N & 0--15 N\\
Usable motor torque $T_*$ & 0.7 N\,m floor & 0.7--2.39 N\,m\\
Brush torque $T_b$ & 0.5 N\,m & 0.5, 0.6 N\,m\\
Target speed $V_x$ & 10 m/min & fixed\\\bottomrule
\end{tabular}''',
 r'''\begin{tabular}{@{}lll@{}}\toprule
Quantity & Baseline / selected design & Study range\\\midrule
Robot mass $m$ & 28.01 kg & fixed\\
Wheel radius $r$ & 30 mm & fixed\\
Gear stages $G_1,G_2$ & $5\times6$ / $5\times7$ & second stage redesigned\\
Total reduction $G$ & 30:1 / 35:1 & 30:1--35:1\\
Transmission efficiency $\eta$ & 0.85 & fixed\\
Design factor $S$ & 2.25 & fixed\\
Panel incline $\alpha$ & $25^\circ$ & 0--25$^\circ$\\
Friction $\mu$ & 0.95 & 0.8--1.0\\
Driven-load fraction $\beta$ & 0.85 & 0.75--0.90\\
External resistance $R_e$ & 15 N & 10--25 N\\
Internal resistance $R_i$ & 5 N & 0--15 N\\
Usable motor torque $T_*$ & 0.7 N\,m stress floor & 0.7--2.39 N\,m\\
Brush torque $T_b$ & 0.50 / 0.60 N\,m & 0.50--0.60 N\,m\\
Target speed $V_x$ & 10 m/min & fixed\\\bottomrule
\end{tabular}'''
)

# Explicitly identify the selected design after the architecture description.
s=s.replace(
'The total mass is 28.01 kg and the wheel radius is 30 mm. The transmission ratios are $G_1=5$ and $G_2=6$, giving $G=G_1G_2=30$. Table~\\ref{tab:design} summarizes the design point and the conditional uncertainty ranges used below.',
'The total mass is 28.01 kg and the wheel radius is 30 mm. The existing transmission is $G_1=5$ and $G_2=6$ ($30{:}1$); the selected high-load redesign retains the first stage and replaces the second-stage driven gear with a $7{:}1$ pair, giving $G=35{:}1$. The $30{:}1$ arrangement is retained as the baseline for design comparisons. Table~\\ref{tab:design} summarizes both configurations and the conditional uncertainty ranges used below.'
)

# Update the selected motor operating point to the actual 35:1 / 0.60 Nm design.
s=s.replace(
'The selected catalog actuator candidate is the brake-equipped A6M80-750H2B1-M17: 750 W at 220 VAC, 2.39 N\\,m rated torque, 8.36 N\\,m peak torque, 3,000 rpm rated speed, 4.60 A rated current, and a 17-bit encoder. Its 24-V holding brake is rated at 3.2 N\\,m. At the worst steady uphill condition and 0.5-N\\,m brush load, the factored motor holding requirement is 0.657 N\\,m, giving a 4.9-times static brake-torque ratio.',
'The selected catalog actuator candidate is the brake-equipped A6M80-750H2B1-M17: 750 W at 220 VAC, 2.39 N\\,m rated torque, 8.36 N\\,m peak torque, 3,000 rpm rated speed, 4.60 A rated current, and a 17-bit encoder. Its 24-V holding brake is rated at 3.2 N\\,m. For the selected $35{:}1$ transmission, a 0.60-N\\,m brush load and the worst steady uphill condition, the factored motor requirement is 0.647 N\\,m at 1,857 rpm (125.8 W). The holding-brake torque is 4.9 times this calculated shaft-torque requirement; the brake is used for stationary holding, not repetitive dynamic deceleration.'
)
# Remove the duplicated brake sentence introduced by the replacement.
s=s.replace(' The motor brake is used for stationary holding, not repetitive dynamic deceleration. At 25$^\\circ$ and 10 m/min,', ' At 25$^\\circ$ and 10 m/min,')
# Add downhill energy per 4.8 m stroke.
s=s.replace(
'At 25$^\\circ$ and 10 m/min, the gravity-driven descent power is 19.4 W, below the resistor\'s nameplate power; resistor thermal duty and transient regenerative energy still require verification.',
'At 25$^\\circ$ and 10 m/min, the gravity-driven descent power is 19.4 W. A 4.8-m downslope stroke releases approximately 558 J of gravitational energy, so the 50-W resistor must absorb the corresponding pulse energy over the stroke; its thermal duty, ambient derating and repeated-cycle temperature still require verification.'
)

# Update the operating point paragraph to the selected 35:1 / 0.60 Nm configuration.
s=s.replace(
'At 10 m/min, the wheel speed is 53.1 rpm and the motor speed is 1,591.5 rpm for $G=30$. For $T_b=0.5$ N\\,m, the factored motor requirement is 0.657 N\\,m, 109.6 W, and 1.26 A torque-constant-equivalent. This is 27.5\\% of rated torque, 14.6\\% of rated power, 27.5\\% of rated current, and 53.1\\% of rated speed. These are factored sizing equivalents, not measured electrical draw.',
'At 10 m/min, the wheel speed is 53.1 rpm. For the selected $35{:}1$ transmission and $T_b=0.60$ N\\,m, the motor runs at 1,856.8 rpm and the factored steady-uphill requirement is 0.647 N\\,m (125.8 W). This corresponds to 27.1\\% of rated torque, 16.8\\% of rated power and 61.9\\% of rated speed. The proportional current equivalent is 1.25 A when scaled from the catalog rated torque/current pair; it is not a measured phase current or an electrical-power prediction.'
)

# Clarify why the 35:1 candidate is chosen over the smallest feasible ratio.
s=s.replace(
'The 126-tooth option (35:1, 144 mm) accepts 0.675 N\\,m at the 0.10-m/s$^2$ target, compared with 0.609 N\\,m for the compact 116-tooth design. Figure~\\ref{fig:codesign} quantifies the trade-off; the 35:1 option is selected for the higher-load feedback study. The proposed gear uses a larger center distance and is assessed below for tooth loading and contact stress.',
'The 126-tooth option (35:1, 144 mm) accepts 0.675 N\\,m at the 0.10-m/s$^2$ target, compared with 0.609 N\\,m for the compact 116-tooth design. The 32.22:1 option therefore leaves only 0.009 N\\,m above the 0.60-N\\,m scenario, whereas 35:1 leaves 0.075 N\\,m. We select 35:1 for the higher-load controller and obstacle studies. The change increases second-stage center distance by 18 mm and the gear outside diameter by 36 mm relative to the 108-tooth baseline; it is a packaging redesign, not a drop-in replacement. Figure~\\ref{fig:codesign} quantifies the trade-off, and the proposed gear is screened below for tooth loading and contact stress.'
)

# Strengthen gear stress section and correct baseline vs proposed geometry.
s=s.replace(
'The two spur stages have 18/90 and 18/126 teeth with modules 1 and 2 mm, respectively. The axial tooth spans of the existing stage geometries are 30 and 40 mm. For preliminary sizing, assume standard $20^\\circ$ full-depth involute teeth, steel elastic modulus 210 GPa, Poisson ratio 0.3, and effective load-bearing width $b$ equal to half the axial span. The reduced width and load multiplier $K=1.5$ represent an assumed load-distribution sensitivity, not measured alignment. Let $r_p,r_g$ be the pitch radii and $T_p$ the pinion torque. Using a Lewis root-stress approximation and Hertz line contact at the pitch point \\cite{gearstrength},',
'The baseline spur stages use 18/90 and 18/108 teeth with modules 1 and 2 mm. The proposed 35:1 redesign replaces the 108-tooth second-stage gear with a 126-tooth gear while retaining the 18-tooth pinion and module 2 mm. STEP geometry gives axial tooth spans of 30 mm for stage 1 and 40 mm for the existing stage-2 components; the proposed 126-tooth gear is assumed to retain the 40-mm face width. For preliminary screening, assume standard $20^\\circ$ full-depth involute teeth, steel elastic modulus 210 GPa, Poisson ratio 0.3, and effective load-bearing width $b$ equal to half the axial span. The reduced width and load multiplier $K=1.5$ represent an assumed load-distribution allowance, not measured alignment. Let $r_p,r_g$ be the pitch radii and $T_p$ the pinion torque. We use a Lewis root-stress approximation and Hertz line-contact estimate at the pitch point \\cite{gearstrength}. These simplified estimates are screening calculations, not ISO 6336 load-capacity ratings; final qualification should use the material, life, lubrication and load-distribution factors required by ISO 6336-2 and ISO 6336-3 \\cite{iso6336_2,iso6336_3}.'
)

# State no gear safety factor or safe peak torque can be claimed from this screen.
s=s.replace(
'These stress values specify material and fatigue-rating requirements; material hardness, shaft fits and tooth fatigue capacity are not identified by the geometry alone.',
'The 2.39-N\\,m rated-torque case is the preliminary continuous-load reference; the 8.36-N\\,m catalog peak is not an approved operating point. No gear safety factor or allowable peak torque is claimed because material grade, hardness, quality, life, lubrication, shaft/bearing deflection and tooth-root geometry are not specified. Until a complete ISO 6336 rating and prototype inspection are available, the servo peak-torque command must be disabled or clamped to a separately verified gearbox limit.'
)

# Use final 35:1 design in retiming result narrative and table.
s=s.replace(
'The reserved acceleration intervals for all three velocity signs are identical for the 30:1, 0.50-N\\,m design and the 35:1, 0.60-N\\,m design. In both cases the uphill limit is 0.136 m/s$^2$; the other bounds are set by the kinematic acceleration cap. Consequently, the path optimization problem is unchanged by the higher-load redesign. This is the link between the mechanical design and motion-planning results: the larger gear restores traction-limited operation without sacrificing the modeled cycle time.',
'The reserved acceleration intervals for all three velocity signs are identical for the 30:1, 0.50-N\\,m baseline and the selected 35:1, 0.60-N\\,m design. In both cases the uphill limit is 0.136 m/s$^2$; the remaining bounds are set by the kinematic acceleration cap. We reran the fine-grid optimizer with the selected 35:1 transmission and 0.60-N\\,m brush load; it returns the same traversal times and numerical brackets as the baseline because the reserved longitudinal envelopes coincide. The path results below therefore correspond to the final high-load design, not an extrapolation from the baseline.'
)
s=s.replace(
'Adaptive retiming of the three workspace references ($h=0.025$ s)',
'Adaptive retiming with the selected 35:1 drive and 0.60-N\\,m brush load ($h=0.025$ s)'
)

# Remove outdated fixed-drag observer ablation from the main narrative; retain its figure at the end.
start=s.index(r'\subsection{Encoder-based constrained feedback}')
end=s.index(r'\subsection{Higher-load feedback and absolute position correction}', start)
s=s[:start]+s[end:]
s=s.replace(r'\subsection{Higher-load feedback and absolute position correction}',r'\subsection{Encoder-based feedback and absolute position correction}')

# Add effective marker-spacing sensitivity based on a 96-case rerun.
marker_table=r'''
\begin{table}[t]
\centering\caption{Absolute-marker spacing sensitivity (96 cases per condition)}\label{tab:markerspacing}
\footnotesize
\begin{tabular}{@{}rrrrr@{}}\toprule
Effective spacing (m)&Nominal peak (mm)&Nominal passes&Combined peak (mm)&Combined passes\\\midrule
0.25&0.690&96&1.367&80\\
0.50&0.690&96&1.367&80\\
0.75&0.690&96&1.367&80\\
1.00&0.690&96&1.367&73\\\bottomrule
\end{tabular}
\end{table}
'''
anchor='The maximum speed in the marker-assisted tests is below 0.148 m/s, without clipping the simulated velocity. These results separate accumulated localization error from short-duration load disturbances. The proposed marker architecture resolves the modeled systematic error under nominal loading; the combined stress condition requires additional force-response margin.'
s=s.replace(anchor,anchor+' Table~\\ref{tab:markerspacing} increases the effective marker interval from 0.25 to 1.0 m. Nominal cases remain below 1 mm throughout this range; under the combined stress condition, the pass count falls from 80/96 to 73/96 at 1.0 m. A 0.50-m interval, equivalent to one missed event in an otherwise 0.25-m sequence, preserves the 80/96 combined-stress pass count. This spacing study does not model false detections, event-timestamp error or wheel slip.')
s=s.replace(r'\end{table}\n\begin{figure}[!t]\n\centering\n\includegraphics[width=\columnwidth]{figures/feedback_v17.pdf}',marker_table+r'\begin{figure}[!t]\n\centering\n\includegraphics[width=\columnwidth]{figures/feedback_v17.pdf}')

# Update limitations to be explicit on markers and obstacle model.
s=s.replace(
'The force model assumes quasi-static normal loading, Coulomb friction, bounded brush torque, and symmetric motoring/braking capacity. The variable-load tests vary resistance and brush torque within the stated bounds. The $z$ and $\\theta$ axes are constrained kinematically rather than by identified actuator torque models, and no jerk limit is imposed. The controller plant is a reduced longitudinal model; it does not include wheel slip dynamics, flexible brush contact, structural vibration, or thermal evolution of the motor and braking resistor. The 220-VAC drive supply is assumed to be tethered or inverter-fed; battery sizing is outside scope. The A6-750RS does not provide integrated STO, so a separate safety circuit is required. The 0.7-N\\,m usable-torque floor is a stress assumption and must be replaced by a measured continuous torque envelope. These limitations define the scope of the present simulation study.',
'The force model assumes quasi-static normal loading, Coulomb friction, bounded brush torque, and symmetric motoring/braking capacity. The obstacle calculation uses a prescribed rigid-wheel pivot, constant hub assistance and a common motor torque budget; it does not resolve a complete multi-contact rigid-drivetrain trajectory, tire compliance, impact, guide retention or wheel-speed accommodation. The $z$ and $\\theta$ axes are constrained kinematically rather than by identified actuator torque models, and no jerk limit is imposed. The controller plant is a reduced longitudinal model; it does not include wheel-slip dynamics, flexible brush contact, structural vibration, marker false detections, event-timestamp error or thermal evolution of the motor and braking resistor. The marker detector is a proposed sensing element, not a selected or tested hardware device. The 220-VAC drive supply is assumed to be tethered or inverter-fed; battery sizing is outside scope. The A6-750RS does not provide integrated STO, so a separate safety circuit is required. The 0.7-N\\,m usable-torque floor is a design stress assumption and must be replaced by a measured continuous torque-speed envelope. Gear material and lubrication are unspecified; the Lewis/Hertz values are not a substitute for an ISO 6336 rating. These limitations define the scope of the present numerical study.'
)

# Sharpen the conclusion around selected design and honest scope.
s=s.replace(
'The proposed framework couples brush loading, motor capacity, gear geometry, traction and motion control. A compact 32.22:1 gear pair reaches the reserved traction ceiling at 0.60 N\\,m brush load, while the 35:1 design provides additional brush-load margin. Preliminary tooth stresses establish the need for gearbox-specific servo torque protection. Adaptive retiming reduces modeled traversal time by 31.4--34.8\\% relative to phase-wise dilation, and the same shared-drive constraints determine when obstacle entry is admissible. The coupled wheel--corner analysis identifies a brush-disengaged transition mode for low-resistance, adequately supported conditions. In longitudinal simulations, the observer reduces nominal tracking error by 76.1\\% relative to tuned PID, and absolute marker correction recovers the 1-mm target in all nominal cases with 500-ppm encoder scale error. The remaining transient error under combined load and lag establishes the force-response requirement for the prototype. The design combines mechanical sizing, obstacle-mode selection and absolute position feedback without requiring independent wheel and brush motors during normal cleaning.',
'The selected 35:1 transmission couples the 0.60-N\\,m brush-load scenario to the 28.01-kg robot while retaining the same reserved traction-limited acceleration envelope as the 30:1, 0.50-N\\,m baseline. At 10 m/min, the selected design requires 0.647 N\\,m at 1,857 rpm under the stated steady-uphill condition. The preliminary tooth-stress screen identifies the need for a material-specific ISO 6336 rating and a verified servo torque limit; it does not certify the proposed gears. Adaptive retiming of the selected drive gives 187.350, 193.544 and 292.767 s for the 28-, 40- and 47-s references, respectively, with same-grid brackets below 0.00005\\%. The coupled wheel--corner model identifies a brush-disengaged 10-mm step-transition mode only for a restricted combination of drag, friction and wheel loading. In longitudinal simulations, the disturbance observer reduces nominal worst-case error by 76.1\\% relative to the independently tuned PID. Absolute-marker correction meets the 1-mm target in all nominal cases at 500-ppm encoder scale error, while the combined lag/noise/delay stress condition passes 80 of 96 cases. The results define a testable design candidate and explicit hardware validation requirements; they do not claim prototype performance.'
)

# Retain the older feedback ablation figure at the end, not as a primary result.
insert='''\\clearpage
\\begin{figure}[!ht]
\\centering
\\includegraphics[width=.88\\textwidth]{figures/feedback_v15.pdf}
\\caption{Earlier fixed-drag observer ablation retained for completeness. The tuned PID comparison and the selected 35:1 design results are reported in the main text.}
\\end{figure}
'''
s=s.replace(r'\clearpage\end{document}',insert+r'\clearpage\end{document}')

p.write_text(s)
print('Updated',p,'chars',len(s))
