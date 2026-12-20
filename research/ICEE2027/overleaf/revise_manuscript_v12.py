from pathlib import Path
p=Path(__file__).parent/'main.tex'
s=p.read_text()
def rep(old,new,tag):
    global s
    n=s.count(old)
    if n!=1: raise RuntimeError(f'{tag}: expected 1 match, got {n}')
    s=s.replace(old,new)
rep(r'\title{Shared-Drive Co-Design and Adaptive Retiming for an Inclined Photovoltaic Cleaning Robot}',r'\title{Shared-Drive Design and Motion Control of an Inclined Photovoltaic Cleaning Robot}','title')
rep(r'''\author{\IEEEauthorblockN{Reza Nadimi, Behrad Mashadi Zamani Jalayer, and Alireza Rezaee\textsuperscript{*}}
\IEEEauthorblockA{Department of Mechatronics, School of Intelligent Systems\\
College of Interdisciplinary Science and Technology, University of Tehran, Tehran, Iran\\
\textsuperscript{*}Corresponding author: arrezaee@ut.ac.ir}}''',r'''\author{\IEEEauthorblockN{Reza Nadimi, Behrad Mashadi Zamani Jalayer, and Alireza Rezaee\textsuperscript{*}}
\IEEEauthorblockA{Department of Mechatronics, School of Intelligent Systems\\
College of Interdisciplinary Science and Technology, University of Tehran, Tehran, Iran\\
\textsuperscript{*}Corresponding author: Dr. Alireza Rezaee, arrezaee@ut.ac.ir}}''','author')
rep(r'''\begin{abstract}
Shared actuation of traction wheels and cleaning brushes couples transmission sizing with motion planning in inclined photovoltaic arrays. This paper develops a CAD-informed shared-drive design and adaptive path-retiming framework for a 28.01-kg robot. STEP tooth geometry identifies a 30:1 transmission and exposes a speed mismatch across 36 catalog motor operating points. A torque--power--traction design window yields a reduction of 28.17--33.93 for a specified replacement-drive envelope, a 0.5-N\,m referred brush load and 0.2-m/s$^2$ uphill acceleration. Adaptive polynomial-extrema exchange attains a 194.89-s traversal with a same-grid numerical gap below 0.001\% and 80.8\% fewer instantiated constraints than 17-point collocation. An independent reachability-based benchmark evaluates the time--accuracy trade-off. An encoder-based disturbance estimator with bounded force control achieves a worst peak error of 0.806 mm across five additional simulated lag, noise and delay stress scenarios, each tested at 96 mechanical parameter combinations. The coupled model also identifies the hub-assist requirement for a 10-mm step.
\end{abstract}''',r'''\begin{abstract}
Cleaning a photovoltaic module on a slope requires the robot to climb while its brushes rotate. In the design studied here, the wheels and brushes share a two-stage gearbox, so brush torque directly reduces the torque available for traction. We reconstructed the gearbox from the SolidWorks STEP files, checked the motors listed in the project report, and derived a joint torque, speed, power, and traction model. The CAD gears give a 30:1 reduction; the report's 25.3:1 value comes from using outside diameters. None of the motors listed in the report reaches the 1,592-rpm input speed required for 10 m/min. A catalog 400-W A6 servo (1.27 N\,m at 3,000 rpm) meets the modeled 0.657-N\,m, 109.6-W demand at the 30:1 ratio for a 0.5-N\,m referred brush load. We then retimed the robot's prescribed-motion trajectories under the derived force limits and tested an encoder-based tracking controller. For the 40-s reference path, adaptive exchange gives a 192.55-s traversal with a same-grid bound gap below 0.001\%; on the coarse grid it uses 80.8\% fewer constraint rows than 17-point collocation. The controller's worst peak error is 0.619 mm across 96 nominal cases and 0.815 mm across 480 lag, noise, and delay stress cases.
\end{abstract}''','abstract')
rep(r'''\section{Introduction}
Photovoltaic soiling reduces energy yield and motivates dry robotic cleaning \cite{ilse}. Parrott \emph{et al.} evaluated a silicone-rubber brush in field operation \cite{parrott}; Fan \emph{et al.} investigated a water-free robot combining rolling-brush dust removal with negative-pressure adsorption \cite{fan}. Coverage and edge detection have been investigated in Webots \cite{farah}, and non-coplanar guide trajectories have been optimized using B\'ezier curves \cite{zhao}. We address the coupled contact and transmission limits of synchronized cleaning motion.

Time-optimal path parameterization (TOPP) is well established: actuator-constrained fixed-path motion was studied by Bobrow \emph{et al.} \cite{bobrow}; convex and reachability-based formulations exploit the squared path rate \cite{verscheure,pham}. Discrete collocation alone need not enforce continuous constraints \cite{pham}. Our emphasis is the integrated shared-drive design constraints and the numerical bound for a fixed path-rate grid, rather than a new general-purpose TOPP formulation. The contribution is an integrated design procedure for shared-drive PV robots: (i) CAD- and catalog-based identification of drivetrain parameters; (ii) an analytical gear-ratio window coupling traction, motor torque, speed, power and brush demand; (iii) adaptive polynomial-extrema constraint generation with same-grid numerical optimality bounds; and (iv) encoder-based feedback assessment under uncertain loading, measurement disturbance and actuator lag. Source models and code are available in \cite{repo,phase2}.''',r'''\section{Introduction}
Dust deposited on photovoltaic modules reduces energy yield, and dry robotic cleaning is attractive where water is limited or manual access is difficult \cite{ilse}. Field studies have demonstrated silicone-rubber roller brushes for dry cleaning \cite{parrott}; other systems combine rolling brushes with negative-pressure dust collection \cite{fan}. Autonomous coverage and edge detection have also been studied in simulation \cite{farah}, while geometric path design has been applied to non-coplanar photovoltaic surfaces \cite{zhao}.

A practical cleaning robot must do more than follow a geometric path. It must maintain traction on an inclined panel while driving the cleaning brushes. In the robot considered here, both functions draw power from one motor through a two-stage transmission. Brush load therefore changes the torque left for climbing, and the gear ratio affects wheel speed, brush speed, and motor operating point at the same time. These interactions motivate a joint mechanical and motion-planning analysis.

Time-optimal path parameterization provides a framework for enforcing actuator and kinematic limits along a fixed path. Early formulations treated manipulator torque limits \cite{bobrow}; later methods developed convex and reachability-based approaches \cite{verscheure,pham}. We apply adaptive constraint exchange to the prescribed robot paths and combine it with a source-based drivetrain audit. The study has three contributions: (1) reconstruction of the actual gear ratios and motor requirements from the project CAD and report; (2) a shared-drive model that links brush torque, traction, and motor torque--speed--power limits; and (3) force-constrained path retiming and encoder-based tracking tests using the resulting design limits. The CAD, analysis scripts, and numerical data are archived with the project \cite{repo,phase2}.''','intro')
rep(r'''The design integrates longitudinal wheels, two dry roller brushes, a two-stage spur transmission and lateral guide wheels (Fig.~\ref{fig:robot}). The Phase II report specifies first-stage power takeoff for brush rotation and second-stage drive to the wheels; its belt mechanism separately adjusts the passive brush height \cite{phase2}. The sensing architecture proposes encoder, infrared, ultrasonic and stereo vision inputs with ESP32 supervision. A SolidWorks mass-property capture (repository \texttt{PICS/22.png}) gives 28.0101 kg; the model includes hidden components. Table~\ref{tab:spec} separates CAD-supported quantities and targets. The wheel STEP geometry resolves the report's inconsistent 30/60-mm radius in favor of 30 mm (360 outer cylindrical faces). The 120-slot input encoder gives nominal increments of 0.0621 and 0.0524 mm at 25.3:1 and 30:1.''',r'''The robot has two longitudinal drive wheels, two dry roller brushes, a two-stage spur gearbox, and lateral guide wheels (Fig.~\ref{fig:robot}). The Phase II report assigns brush rotation to the first gearbox stage and wheel drive to the second. A separate belt mechanism adjusts the passive brush height; it is not the brush-rotation transmission \cite{phase2}. The SolidWorks mass-property capture gives a total mass of 28.01 kg. Table~\ref{tab:spec} lists the principal design inputs and targets. The wheel STEP file resolves the report's inconsistent 30/60-mm radius: the modeled wheel radius is 30 mm. The original 120-slot encoder would provide a nominal wheel increment of 0.0524 mm at 30:1. The servo candidate evaluated below has a 17-bit motor encoder, whose ideal wheel-side increment is 0.0000479 mm.''','robot paragraph')
rep(r'''The original 120-slot encoder would provide a nominal wheel increment of 0.0524 mm at 30:1. The servo candidate evaluated below has a 17-bit motor encoder, whose ideal wheel-side increment is 0.0000479 mm.
\begin{table}[t]''',r'''The original 120-slot encoder would provide a nominal wheel increment of 0.0524 mm at 30:1. The servo candidate evaluated below has a 17-bit motor encoder, whose ideal wheel-side increment is 0.0000479 mm.
\begin{figure*}[!t]
\centering
\includegraphics[width=.78\textwidth]{figures/alternatives/fig1_v2_schematic.pdf}\\[-1mm]
\includegraphics[width=.47\textwidth,height=25mm,keepaspectratio]{figures/cad_assembly.png}\hfill
\includegraphics[width=.47\textwidth,height=25mm,keepaspectratio]{figures/cad_drivetrain.png}
\caption{Robot architecture and source CAD: (a) functional layout showing the dual brushes and two-stage gear set; (b) complete SolidWorks assembly; (c) exposed drivetrain. The schematic is illustrative and not to scale.}
\label{fig:robot}
\end{figure*}
\begin{table}[t]''','robot figure')
rep(r'''STEP topology contains 18, 90, 18 and 108 cylindrical tooth-tip faces on pinion 1, gear 1, pinion 2 and gear 2, respectively; their outer radii are 10, 46, 20 and 110 mm. The inferred standard full-depth modules are 1 and 2 mm, consistent with the imported shaft-center distances 54 and 126 mm. Thus $G_1=90/18=5$, $G_2=108/18=6$, and $G=30$, whereas the report computes $92/20\times220/40=25.3$ using outside diameters. The original exploded gearbox animation corroborates the two-stage topology. The import XML also reports unsupported path, gear and lock constraints. Direct inspection of the stored SLX archive confirms the 28-, 40- and 47-s scenarios use direct workspace position inputs, two derivative blocks and converters with \texttt{Unit=1} (inherited destination units \cite{mathworksconverter}). The longitudinal joint SIDs are 3686, 3728 and 4344; all use \texttt{InputMotion}, \texttt{ComputedTorque} and disabled force sensing. The prismatic connections support metre-scale coordinates. We use these prescribed-motion paths as the geometric references for constrained planning.''',r'''The STEP files contain 18, 90, 18, and 108 tooth-tip cylindrical faces on the first pinion, first gear, second pinion, and second gear. Their inferred pitch radii and the imported shaft-center distances are consistent with modules of 1 and 2 mm. The resulting stage ratios are $G_1=90/18=5$ and $G_2=108/18=6$, giving $G=30$. The report's value of 25.3 is obtained by dividing outside diameters, which do not give the gear ratio. The stored Simscape model uses prescribed joint motion and has force sensing disabled. We therefore use its workspace trajectories as geometric references; the existing animation is not evidence that the selected motor can supply the required torque.''','transmission audit')
rep(r'''The motor specification reproduced in Phase II, Fig.~2-2, lists ZYTD-520 geared-output data at 12 and 24 V for 18 internal reductions each \cite{phase2}. We transcribed all 36 rated operating points, converting kgf\,cm to N\,m. At the target $v=10/60$ m/s, the wheel turns at 53.1 rpm, so the required input speed is $60Gv/(2\pi r)$, or 1342 rpm (report) and 1592 rpm (CAD inference). The fastest listed output is 555 rpm unloaded and 460 rpm rated. Consequently, neither transmission meets the speed target with any listed variant, even unloaded (4.13 or 3.49 m/min). The maximum mechanical power among the catalog rated points is 2.27 W; the un-factored gravity-only input power at 25 degrees is 22.8 W for the specified speed and efficiency. The near-1-N\,m ratings occur only at 7--11 rpm (24 V). Combining maximum speed and maximum torque from different variants would be invalid.
A replacement must satisfy speed and continuous torque simultaneously. For $G=30$, $T_b=0.5$ N\,m and the worst steady uphill loads of Table~\ref{tab:unc}, (\ref{eq:shared}) requires 0.657 N\,m at 1592 rpm (109.6 W factored mechanical input). A hypothetical 0.7-N\,m floor implies at least 116.7 W there, prior to electrical losses. The 0.5-N\,m value is an assumed referred rotational brush load; the report's $25$ N times 20 mm sizing is for the separate brush-height mechanism, not a measured rotational brush load. The same requirement for $G=25.3$ is 0.755 N\,m at 1342 rpm. Figure~\ref{fig:motor} establishes the required motor operating region.''',r'''The Phase II report lists 36 ZYTD-520 geared-motor operating points at 12 and 24 V \cite{phase2}. We transcribed the rated speed and torque for every listed reduction and converted the torque values from kgf\,cm to N\,m. At 10 m/min, a 30-mm wheel turns at 53.1 rpm. The motor-side speed is therefore 1,592 rpm with the CAD-derived 30:1 gearbox and 1,342 rpm with the report's 25.3:1 value. The fastest motor in the report reaches 555 rpm unloaded and 460 rpm at its listed rated point. None of the 36 options can meet the required speed. The largest rated mechanical power in the table is 2.27 W, compared with 22.8 W of un-factored gravity-only input power at 25$^\circ$ and 10 m/min. The high-torque catalog variants are much slower; their maximum torque and maximum speed cannot be combined into one operating point.

We therefore screened a commercially listed A6M60-400H2B1-M17 AC servo with the A6-400RS drive. The motor is rated at 400 W, 1.27 N\,m, and 3,000 rpm, with a 17-bit encoder; the drive is rated for 2.8 A continuous output \cite{a6motor,a6drive}. At $G=30$, the 0.5-N\,m referred brush-load case requires 0.657 N\,m at 1,592 rpm, corresponding to 109.6 W and 1.29 A using the published torque constant. This is 51.8\% of rated torque, 27.4\% of rated power, and 53.1\% of rated speed. The 0.5-N\,m brush torque is a design scenario, not a measured brush load; the report's 25-N force at a 20-mm arm sizes the separate brush-height mechanism. The A6 candidate uses a 220-V AC supply, so it is suitable as a catalog reference for a tethered or inverter-fed prototype, not a drop-in battery-powered solution. Its built-in brake is a holding brake, not a dynamic brake. The A6-400RS requires an external braking resistor of at least 45 $\Omega$; its DC-link capacitor absorbs 26.29 J \cite{a6drive}. The resistor's thermal rating must be selected for the actual downhill duty cycle.
\begin{table}[t]
\centering\caption{Catalog servo candidate and drive ratings}\label{tab:servo}
\begin{tabular}{@{}lll@{}}\toprule
Item & Rating & Source\\\midrule
Motor & A6M60-400H2B1-M17 & Catalog\\
Rated power / torque & 400 W / 1.27 N\,m & Catalog\\
Rated / maximum speed & 3,000 / 6,000 rpm & Catalog\\
Rated current / encoder & 2.51 A / 17 bit & Catalog\\
Drive & A6-400RS, 2.8 A continuous & Manual\\
External resistor minimum & 45 $\Omega$ & Manual\\
DC-link absorption & 26.29 J & Manual\\\bottomrule
\end{tabular}
\end{table}
\begin{figure*}[!t]
\centering
\includegraphics[width=.485\textwidth]{figures/motor_audit.pdf}\hfill
\includegraphics[width=.485\textwidth]{figures/motor_selection_v11.pdf}
\caption{Motor selection. (a) The 36 geared motors listed in the original report do not reach the required motor speed. (b) The A6 servo candidate's rated operating point and utilization at the modeled 30:1, 0.5-N\,m brush-load operating point.}
\label{fig:motor}
\end{figure*}''','motor section')
rep(r'''This requires $T_c>B$, $F_d\le\mu\beta mg\cos\alpha$, and a nonempty interval; for $B=0$ replace the power bound by $P_c\ge\omega_w A$. The wheel power is independent of $G$, but brush power increases with $G$: higher reduction trades torque margin for speed and power. For the uncertainty-box worst uphill loads and design envelope $(T_c,P_c,\Omega_c)=(0.7$ N\,m, $120$ W, $1800$ rpm$)$, the 0.5-N\,m brush case gives $27.19\le G\le33.93$ for steady travel and $28.17\le G\le33.93$ at $a_d=0.2$ m/s$^2$. The inferred 30:1 CAD design lies inside both. The 0.2-m/s$^2$ specification is a no-reserve sizing target: a 3\% traction reserve reduces the worst uphill acceleration ceiling from 0.296 to 0.136 m/s$^2$. At 30:1, the first-stage output rotates at 318 rpm at the target wheel speed before the belt ratio; brush speed is coupled to travel, vanishing at a stop and changing sign at reversal in a fixed transmission. For an unknown rotational speed ratio $k_b$ between the first-stage output and active brush, $|\omega_b|=k_b G_2|v|/r$. A prescribed brush-speed ceiling $\Omega_b$ is enforced by replacing $V_x$ with $\min(V_x,r\Omega_b/(k_bG_2))$. A positive minimum brush speed cannot hold through rest-to-rest transitions. Crucially, the brush revolutions per longitudinal metre are $k_bG_2/(2\pi r)$, independent of retiming. At $k_b=1$ this is 31.83 rev/m and 318 rpm at 10 m/min; the 28.8-m source traverse yields 916.7 revolutions. At 9 m/min the rotation rate drops to 286 rpm but the revolutions per metre are unchanged. These are kinematic cleaning-dose proxies; contact pressure and dust removal require calibration. The height-adjustment belt must not be used as evidence of the rotational ratio. At 0.6 N\,m the steady interval shrinks to $[30.45,31.42]$ and the acceleration interval is empty. With a fixed 18-tooth second-stage pinion, 21 integer gear counts (102--122 teeth) satisfy the 0.5-N\,m acceleration window; a change from 108 teeth requires revising the shaft-center distance and checking tooth strength and packaging. Figure~\ref{fig:window} maps the design tradeoff. To screen the electrical requirements, take a hypothetical 24-V permanent-magnet drive with $K_t=K_e=0.10$ in SI units, $R_m=0.45\,\Omega$, and $|i|\le7$ A. For signed shaft torque $T=K_t i$ and speed $\omega$, $u=K_e\omega+R_m i$ and $P_e=u i=T\omega+R_m i^2$. Intersect these limits with $|T|\le\min(0.7,120/|\omega|)$ and $|\omega|\le1800$ rpm. At 1592 rpm the 0.7-N\,m operating point requires 7 A and 19.82 V; at 1800 rpm the power limit reduces torque to 0.637 N\,m. The four-quadrant screen requires a regenerative or dissipative drive (up to 120 W of mechanical braking power) and winding thermal capacity for up to 22.05 W of copper loss. This defines a replacement specification rather than identifying a vendor motor.''',r'''The interval is nonempty only when $T_c>B$ and the traction condition $F_d\le\mu\beta mg\cos\alpha$ is satisfied. For $B=0$, the power inequality reduces to $P_c\ge\omega_w A$. Using the published A6 ratings $T_c=1.27$ N\,m, $P_c=400$ W, and $\Omega_c=3000$ rpm, the 0.5-N\,m brush case gives $12.52\le G\le56.55$ for $a_d=0.2$ m/s$^2$. The CAD ratio of 30 lies well inside this interval (Fig.~\ref{fig:window}). The interval is bounded below by motor torque and above by motor speed; the 400-W power limit is not active at this operating point. The 0.2-m/s$^2$ value is a no-reserve sizing target. Applying a 3\% traction reserve reduces the worst-case uphill acceleration from 0.296 to 0.136 m/s$^2$, so the robust path planner uses a lower 0.1-m/s$^2$ acceleration cap.

The first-stage output rotates at 318 rpm at 10 m/min. If $k_b$ is the unknown ratio from that output to the active brush, then $|\omega_b|=k_bG_2|v|/r$. The corresponding brush revolutions per metre are $k_bG_2/(2\pi r)$; for $k_b=1$, this is 31.8 rev/m. These are kinematic values, not measured cleaning performance. The belt shown in the project animation adjusts brush height and does not establish the brush-rotation ratio.
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/design_window.pdf}
\caption{Admissible total reduction for the A6 motor candidate. The 30:1 CAD ratio satisfies the torque, speed, and power bounds for the modeled brush loads.}
\label{fig:window}
\end{figure}''','design window paragraph')
rep(r'''For a local wheel load $W$ and sharp step $h<r$, the corner moment condition is $\tau+P(r-h)\ge W\sqrt{2rh-h^2}$, with horizontal hub force $P$. The 10-mm target gives a 22.36-mm moment arm (Fig.~\ref{fig:mechanics}(b)); the moment ranges up to 6.14 N\,m if one wheel carries the full weight on a horizontal plane. The report's lateral-wheel model uses $w/2=25$ mm, $r=30$ mm and $N_{aux}=mg\cos25^\circ/2$; it gives $F_y=N_{aux}(w/2)/\sqrt{r^2-(w/2)^2}=187.7$ N. Its own factored servo expression $(F_y r+1.5)\times2.25$ evaluates to 16.0 N\,m, not 12.12 N\,m. The assumed load partition and pivot geometry are unvalidated; for a general linkage $|\tau_s|\ge |F_y\,\dd y/\dd\phi|/\eta_s$. A local dynamic extension uses the corner as pivot on a horizontal approach. Let $\phi_0=\cos^{-1}((r-h)/r)$, $\phi=\phi_0-\vartheta$, and $M_w=W/g$. Then, with effective inertia $J_w$ about the pivot,
\begin{align}
\tau &=J_w\ddot\vartheta+r(W\sin\phi-P\cos\phi),\\
N &= W\cos\phi+P\sin\phi-M_wr\dot\vartheta^2,\\
F_t &=M_wr\ddot\vartheta-P\cos\phi+W\sin\phi.
\end{align}
The contact requires $N>0$, $|F_t|\le\mu N$. With no hub push and quasi-static motion, $h/r\le1-1/\sqrt{1+\mu^2}$; at $\mu=0.8$ the limit is 6.57 mm. For a 10-mm step and half the weight on the wheel, the minimum initial quasi-static push is 23.06 N. A one-second cubic rest-to-rest corner rotation with assumed 0.5-kg wheel inertia, half of the shared-drive torque budget (2.359 N\,m), three load fractions, three friction values and four push levels passes the sampled contact and torque conditions in 10 of 36 cases. At half load and $\mu=0.8$, a 45-N push gives 2.237 N\,m peak torque and 0.744 peak friction utilization; 30 N exceeds the allocated torque. This local inverse-dynamics test motivates load-sharing and hub-assist design. Full-vehicle contact, guide retention and linkage clearance remain prototype verification tasks.''',r'''For a wheel of radius $r$ climbing a sharp step of height $h<r$, the contact geometry gives the horizontal moment arm $d=\sqrt{2rh-h^2}$. A wheel torque $\tau$ and horizontal hub-assist force $P$ must satisfy $\tau+P(r-h)\ge Wd$, where $W$ is the load carried by that wheel (Fig.~\ref{fig:mechanics}). For the 10-mm step target and 30-mm wheel, $d=22.36$ mm. The report's lateral-guide calculation gives $F_y=187.7$ N. Substitution into its factored servo expression gives 16.0 N\,m, rather than the reported 12.12 N\,m. For a general linkage, the required servo torque is $|\tau_s|\ge |F_y\,\dd y/\dd\phi|/\eta_s$; the linkage Jacobian and load sharing must be measured before final servo selection.

For the local wheel--corner model, let $\phi_0=\cos^{-1}((r-h)/r)$ and $\phi=\phi_0-\vartheta$. With effective inertia $J_w$ about the pivot, the wheel torque, contact normal, and tangential force are
\begin{align}
\tau &=J_w\ddot\vartheta+r(W\sin\phi-P\cos\phi),\\
N &= W\cos\phi+P\sin\phi-M_wr\dot\vartheta^2,\\
F_t &=M_wr\ddot\vartheta-P\cos\phi+W\sin\phi.
\end{align}
Contact is maintained when $N>0$ and $|F_t|\le\mu N$. Without hub assistance, the quasi-static step limit is $h/r\le1-1/\sqrt{1+\mu^2}$; for $\mu=0.8$, this is 6.57 mm. A 10-mm step therefore requires assistance or load transfer. We evaluated a cubic rest-to-rest wheel rotation for 0.5-, 1-, and 2-s motions, three local load fractions, and three friction coefficients. An admissible hub-assist interval exists in 24 of the 27 combinations. The three failures occur at 75\% local wheel load and $\mu=0.6$, where the remaining wheels cannot provide the required traction. At 50\% load and $\mu=0.8$, a 1-s transition requires at least 24.8 N of hub assistance. This is a local rigid-wheel calculation; full-vehicle contact, guide retention, and linkage clearance remain to be checked.''','step model')
rep(r'''This is a local rigid-wheel calculation; full-vehicle contact, guide retention, and linkage clearance remain to be checked.
\section{Force-Constrained Path Parameterization}''',r'''This is a local rigid-wheel calculation; full-vehicle contact, guide retention, and linkage clearance remain to be checked.
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/mechanics_refined.pdf}
\caption{Mechanical models used in the analysis: (a) longitudinal force balance on an inclined panel; (b) wheel contact at a sharp step.}
\label{fig:mechanics}
\end{figure}
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/step_assist_v11.pdf}
\caption{One-second 10-mm step transition: minimum hub-assist force and remaining-wheel traction margin versus local wheel-load fraction.}
\label{fig:stepassist}
\end{figure}
\section{Force-Constrained Path Parameterization}''','mechanics and step figures')
rep(r'''The repository contains scripts with 28, 40 and 47 s strictly increasing time arrays. A fourth script has non-monotone timestamps and is excluded. The synchronized reference $\mathbf q(u)=[x(u),z(u),\theta(u)]^\top$ is reconstructed with PCHIP \cite{fritsch}; endpoint slopes are set to zero by cubic Hermite interpolation. Here $u$ is source time and $x=s_x x_{\rm src}$. The unscaled SLX connections support the primary metre-scale interpretation, but the model has not been compiled and the joint-frame calibration remains unverified. Accordingly, $s_x\in\{0.01,0.1,1\}$ m/source unit is varied; $z$ remains in source units and $\theta$ in degrees. The auxiliary bounds in Table~\ref{tab:unc} are explicit study assumptions. The principal solver comparison uses the no-brush force envelope; the shared-drive study evaluates both reductions. Common stationary points ($\mathbf q'=0$) divide the path into phases. We retain their path ordering and constrain $0<\dot u\le1$, disallowing compression of the original source clock. All compared same-path methods satisfy the same speed, acceleration and robust force constraints. The source-clock cap is a common policy rather than an actuator limit; supplementary clock-cap sensitivity is retained in the dataset.''',r'''The project provides synchronized workspace trajectories with source durations of 28, 40, and 47 s. A fourth file contains non-monotone timestamps and is excluded. We reconstruct $\mathbf q(u)=[x(u),z(u),\theta(u)]^\top$ with PCHIP interpolation \cite{fritsch}, setting the endpoint slopes to zero. Here $u$ is source time and $x=s_xx_{\rm src}$. Because the stored Simscape model prescribes joint motion rather than solving motor forces, these trajectories define the paths to be retimed; they are not dynamic validation data. We vary the longitudinal scale over $s_x\in\{0.01,0.1,1\}$ m per source unit. The main results use $s_x=1$; vertical coordinates remain in source units and the joint-frame calibration is retained as a design input for later measurement. All methods use the same path and the same velocity, acceleration, and robust force limits. We preserve the source path ordering and impose $0<\dot u\le1$, so the original source clock is not compressed.''','path reconstruction')
rep(r'''Subdivide each polynomial interval into cells of maximum length $h$ without crossing spline knots. On cell $i$ of width $h_i$, use $y=(u-u_i)/h_i\in[0,1]$ and
\begin{equation}
 w(y)=(1-y)w_i+yw_{i+1},\qquad 0\le w_i\le1.
\end{equation}
For axis $j$, calculate $M_{ij}=\max_{y\in[0,1]}|q_j'(u_i+h_i y)|$ from the endpoints and the stationary point of the quadratic derivative. The sufficient continuous speed condition is
\begin{equation}
 w_i,w_{i+1}\le (V_j/M_{ij})^2\quad(M_{ij}>0).
\end{equation}
Let $f(y)=q_j''w+q_j'(w_{i+1}-w_i)/(2h_i)$. This is a quadratic polynomial with coefficients affine in the two endpoint variables. Its degree-two Bernstein coefficients are
\begin{align}
 B_0=f(0),\ B_2=f(1),\quad B_1=2f(1/2)-\tfrac12(B_0+B_2).
\end{align}
Since $f(y)$ is a convex combination of $B_0,B_1,B_2$ on $[0,1]$, placing all three coefficients in the corresponding acceleration interval guarantees the inequality throughout the cell. Each endpoint is evaluated using its own cell polynomial; this treats acceleration jumps without mixing derivatives from adjacent splines. These sufficient constraints are conservative; their conservatism is investigated by grid refinement.''',r'''Each spline interval is divided into cells of length at most $h$, without crossing a spline knot. On cell $i$, let $y=(u-u_i)/h_i\in[0,1]$ and approximate the squared path rate by the affine function
\begin{equation}
 w(y)=(1-y)w_i+yw_{i+1},\qquad 0\le w_i,w_{i+1}\le1.
\end{equation}
The speed constraint is enforced using the maximum of $|q_j'|$ on the cell. The acceleration $q_j''w+q_j'w'/2$ is quadratic in $y$; its three degree-two Bernstein coefficients are affine in $w_i,w_{i+1}$. Requiring all three coefficients to lie inside the prescribed acceleration interval guarantees the bound throughout the cell. This gives linear constraints in the nodal squared rates and avoids checking only a few sample points. The conservatism introduced by the cell approximation is measured by grid refinement.''','discretization')
rep(r'''The physical time of a cell is the exact integral of $1/\sqrt w$:
\begin{equation}
 \min_{\{w_i\}}\ J=\sum_i\frac{2h_i}{\sqrt{w_i}+\sqrt{w_{i+1}}}.
 \label{eq:obj}
\end{equation}
The objective is convex (the reciprocal is convex decreasing on positive arguments and the denominator is concave); all discrete constraints are linear. We initialize with feasible constant phase dilation, also solve an LP maximizing the sum of nodal $w$, and refine the better feasible point by conditional-gradient iterations with line search. For feasible $w$ and linear minimizer $v$, $\nabla J(w)^\top(w-v)$ upper-bounds suboptimality on this conservative discrete feasible set. This certificate does not establish continuous-path time optimality. The code uses SciPy HiGHS. The conditional-gradient bound follows from convexity \cite{jaggi}.''',r'''The traversal time is the exact integral of $1/\sqrt{w}$ on each affine cell, giving
\begin{equation}
 \min_{\{w_i\}}\ J=\sum_i\frac{2h_i}{\sqrt{w_i}+\sqrt{w_{i+1}}}.
 \label{eq:obj}
\end{equation}
The objective is convex and the cell constraints are linear. We obtain a feasible initial trajectory by phase-wise time dilation, then improve it with conditional-gradient iterations and a line search. The Frank--Wolfe linearization gap provides a lower bound on the optimum of the discretized problem \cite{jaggi}.''','objective')
rep(r'''Let $\mathcal F_h$ be the set of piecewise affine $w$ satisfying the continuous inequalities on the chosen grid, and $\mathcal B_h$ the Bernstein inner set. Define an outer polytope $\mathcal C_h$ by enforcing the exact speed-squared and acceleration inequalities only at $y=0,1/2,1$ in each cell. Then
\begin{equation}
\mathcal B_h\subseteq\mathcal F_h\subseteq\mathcal C_h.
\end{equation}
The inequalities in $\mathcal C_h$ are linear in $w_i,w_{i+1}$. Minimize (\ref{eq:obj}) on $\mathcal C_h$ with the same conditional-gradient procedure. If the linear minimization oracle returns $v$ for the gradient at $w_c$, convexity yields the lower bound
\begin{equation}
 L_h=J(w_c)-\nabla J(w_c)^\top(w_c-v)\le J_h^*,
\end{equation}
where $J_h^*$ denotes the minimum over $\mathcal F_h$. A zero nodal value in an LP initialization is regularized by a small convex mixture with a feasible constant-rate plan before taking gradients.

A collocation solution need not be feasible between nodes. For each cell and axis, evaluate $q_j'^2w_c$ (degree at most five) and $f_j=q_j''w_c+q_j'w_c'/2$ (degree at most two) at endpoints and at the real roots of their derivatives inside the cell. Let $r_v$ denote the maximum ratio of speed magnitude to its limit, and $r_a$ the maximum of the ratios $f_{j,\max}/\overline a_j$ and $f_{j,\min}/\underline a_j$ over all cells and axes, with strictly positive upper and negative lower acceleration bounds. With
\begin{equation}
 k=\max\{1,r_v,\sqrt{r_a}\},\qquad w_f=w_c/k^2,
\end{equation}
velocity magnitudes scale by $1/k$ and accelerations by $1/k^2$. Since the robust acceleration intervals contain zero, this scaling preserves admissibility and the source-clock cap. It also preserves the path and continuity of physical velocity. Therefore $w_f\in\mathcal F_h$ and
\begin{equation}
 L_h\le J_h^*\le U_h=\min\{J(w_b),kJ(w_c)\},\label{eq:bracket}
\end{equation}
where $w_b$ is any Bernstein-feasible solution. The bounds apply to the chosen grid, not unrestricted continuous TOPP. LP and root calculations use floating-point tolerances.

Uniform repair is conservative when a single cell has a large violation. To reduce this effect, use an exchange method \cite{reemtsen}: at each iterate find the maximizers of the normalized speed-squared and signed acceleration constraints by polynomial root finding. For every ratio $R(y^*)>1+\epsilon$, append the corresponding linear inequality at $y^*$ to the outer polytope and re-solve. For $b(y)=[1-y,y]^\top$, the speed cut is $(q_j')^2 b^\top w/V_j^2\le1$ and an acceleration cut has coefficient $[q_j''b+q_j'[-1,1]^\top/(2h_i)]/a_{\rm lim}$, with the lower limit negative. All cuts hold on $\mathcal F_h$, so every relaxation remains an outer approximation. At each iteration compute a lower bound from the linear oracle and an upper bound by dilation of the current candidate. Retain the maximum lower and minimum upper bounds across iterations, producing nested numerical brackets even if the individual solver objectives are not monotone. Stop when no normalized violation exceeds $10^{-6}$, or after 12 rounds per phase. Use a $10^{-9}$ extra time-dilation guard. This gives a feasible candidate even at the iteration cap; a small bound gap is a posteriori evidence of solution quality. All reported bounds use floating-point LP and root tolerances, and no jerk or closed-loop error guarantee follows.''',r'''The adaptive exchange method starts from an outer relaxation that enforces the speed and acceleration inequalities at three points in each cell. This relaxation is solved using the same convex objective. The candidate is then checked at the exact polynomial extrema, found from the roots of the derivative polynomials. Whenever an extremum violates a limit, the corresponding linear inequality is added at that location and the relaxation is solved again. This repeats until all normalized violations are below $10^{-6}$ or 12 exchange rounds have been reached.

The lower bound comes from the Frank--Wolfe linearization gap. A feasible upper bound is obtained by uniformly dilating the candidate in time until its exact polynomial extrema satisfy all speed and acceleration limits. The resulting interval $[L_h,U_h]$ brackets the optimum for the selected piecewise-affine grid. The reported bounds use floating-point LP and polynomial-root calculations; they are not exact-arithmetic certificates and do not bound an unrestricted continuous-time problem.''','adaptive exchange')
rep(r'''This is a constraint-efficiency result, not a runtime advantage over existing TOPP solvers.
\begin{table}[t]''',r'''This is a constraint-efficiency result, not a runtime advantage over existing TOPP solvers.
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/exchange.pdf}
\caption{Coarse-grid convergence of adaptive constraint exchange. Left: feasible traversal time and initial lower bound as the maximum source interval is refined. Right: numerical bracket width.}
\label{fig:grid}
\end{figure}
\begin{table}[t]''','exchange figure')
rep(r'''Following the backward-controllable-set and forward greedy structure of TOPP-RA \cite{pham}, we independently project each two-node collocation polytope onto $w_i$, subject to the admissible interval for $w_{i+1}$. Because every local inequality contains the origin, each backward projection is an interval $[0,K_i]$. Set $K_N=1$ and start from $w_0=K_0$ (clock endpoints are free at common physical stationary points); choose the largest feasible $w_{i+1}\le K_{i+1}$ on the forward pass. Audit the same continuous extrema and repair each phase by dilation. This adaptation compares the same paths, cells, and physical limits, rather than invoking the external software package or claiming its standard optimality theorem for the modified endpoint policy. At $h=0.2$ s, 17-point reachability yields 210.23 s after repair; at $h=0.05$ s it gives 192.94 s, versus 192.67 s for exchange. Median runtimes over three repetitions for reachability are 0.55 and 2.66 s, respectively (single-threaded BLAS); exchange timings from the preceding fixed-collocation run are 2.20 and 2.88 s (illustrative timings, not a repeated cross-platform benchmark). The greedy baseline is competitive on the fine grid and faster on the coarse grid. The distinguishing feature of exchange is its continuous-interval numerical bracket, not universal runtime superiority.''',r'''We also implemented a reachability baseline following the backward-controllable-set and forward-pass structure of TOPP-RA \cite{pham}. It uses the same path, cells, and force limits, followed by the same continuous-extrema audit and time dilation. This is an independent implementation of the reachability procedure, not a run of the published TOPP-RA software. At $h=0.2$ s, the repaired 17-point reachability solution takes 210.23 s, compared with 194.89 s for adaptive exchange. At $h=0.05$ s, the two methods give 192.94 and 192.67 s, respectively. Reachability is faster in the measured runs; adaptive exchange gives the tighter numerical bracket and requires fewer constraint rows than dense fixed collocation.''','reachability')
rep(r'''Using (\ref{eq:sharedcap}), we swept six brush-torque scenarios at both ratios, with the same hypothetical $T_*$ interval, slope and resistance set, and the 40-s reference. The planner rejects cases with insufficient force to sustain uphill travel. For $T_*=0.7$ N\,m, the steady-load torque threshold for the brush is 0.396 N\,m at $G=25.3$ and 0.587 N\,m at $G=30$. In the 0.5-N\,m scenario, the former has $\overline a_+=-0.629$ m/s$^2$, whereas the latter remains traction-limited with $\overline a_+=0.296$ m/s$^2$. At 0.6 N\,m, both are infeasible. All five feasible cases yield 192.67 s at $h=0.05$ s because the active robust acceleration intervals remain unchanged; their numerical brackets are below 0.001\%. The result links gearbox geometry and brush loading to planning feasibility.''',r'''The shared-drive sensitivity study uses a derated motor torque floor of 0.7 N\,m, below the A6 motor's 1.27-N\,m rating. Under the worst-case uphill loads, the maximum steady brush torque is 0.396 N\,m with the report's 25.3:1 ratio and 0.587 N\,m with the CAD-derived 30:1 ratio. At a 0.5-N\,m brush load, the 25.3:1 transmission cannot sustain uphill motion ($\overline a_+=-0.629$ m/s$^2$), whereas the 30:1 transmission remains feasible and is limited by tire traction ($\overline a_+=0.296$ m/s$^2$). At 0.6 N\,m, neither ratio is feasible under the 0.7-N\,m derated torque floor. This comparison shows why the gear ratio must be assessed with the brush load included.''','shared drive')
rep(r'''The earlier ideal-velocity and ideal-force observer tests are retained in supplementary data. Here we test the 30:1 shared drive with 3\% force reserve, a 0.15-m/s reference ceiling, and 0.1-m/s$^2$ longitudinal acceleration cap (219.27-s reference). The exact cell-time inverse $u-u_i=\sqrt{w_i}\Delta t+w'\Delta t^2/4$ supplies the reference. The plant has Coulomb/static drag, the speed-dependent shared-drive capacity and a first-order force response; actual force and velocity are not supplied to the controller. It starts at the gravity holding force. The measured grade has a deterministic $\pm0.15^\circ$ bias; encoder increments are 0.0524 mm. For the primary test add 20-$\mu$m sinusoidal position disturbance at 37 Hz.''',r'''The tracking study uses the 30:1 gearbox, the A6 motor's 17-bit encoder, a 3\% traction reserve, a 0.15-m/s speed reference, and a 0.1-m/s$^2$ acceleration cap. The resulting 40-s source trajectory takes 219.27 s. The plant includes Coulomb and static friction, a first-order motor-force response, and the shared wheel--brush torque limit. The controller receives quantized position measurements only; it does not receive true velocity or realized motor force. A deterministic $\pm0.15^\circ$ grade bias and a 20-$\mu$m, 37-Hz position disturbance are included in the nominal tests. The 17-bit encoder gives an ideal wheel-side count of 0.0000479 mm; the injected measurement disturbance is therefore the dominant position-measurement error.''','feedback setup')
rep(r'''where $b=35$ s$^{-1}$, $\hat H=mg\sin\hat\alpha$, $\hat f$ is a projected Coulomb/static-friction model and $|\hat d|\le2$ m/s$^2$. Above 0.025 m/s, transfer the low-frequency disturbance into the drag estimate with $\dot{\hat R}=-5m\hat d\,\mathrm{sgn}(\hat v)$, projected to $[10,25]$ N; the residual state is adjusted consistently. Initialize $\hat R=17.5$ N. The force command uses 20-ms preview of reference acceleration and friction direction, plus position and velocity feedback with $k_p=900$ s$^{-2}$, $k_d=65$ s$^{-1}$, and cancels $m\hat d$. For the nominal unsaturated lag model, $k_d>\tau_f k_p$ satisfies the cubic Routh condition; this is not a nonlinear observer stability proof. A velocity-dependent force governor bounds the command by $\hat H+\hat R\sigma_r-m\hat d+m k_g(\pm V_g-\hat v)$ with $V_g=0.163$ m/s and $k_g=30$ s$^{-1}$. The command is further clipped to the conservative capacity estimated using friction, torque and resistance bounds and the measured-grade error bound. Actual velocity is integrated, never clipped.''',r'''Here $b=35$ s$^{-1}$, $\hat H=mg\sin\hat\alpha$, and $\hat f$ is a projected Coulomb/static-friction estimate. The disturbance state is limited to $|\hat d|\le2$ m/s$^2$. Above 0.025 m/s, the low-frequency disturbance is transferred into a drag estimate $\hat R$, constrained to 10--25 N. The force command combines a 20-ms preview of the reference acceleration, position and velocity feedback ($k_p=900$ s$^{-2}$, $k_d=65$ s$^{-1}$), and disturbance compensation. A velocity governor and a conservative force limit enforce the speed and traction margins. The plant velocity is integrated from the applied force; it is not clipped to the reference limit.''','observer details')
rep(r'''Compare with a position-based velocity observer and conventional fixed-drag PI-D (gains 16, 12, 32), and with fixed-drag high-gain PD using the same preview and governor but no drag adaptation. Test 64 mechanical vertices and 32 uniform interior samples (seed 2027) at 1- and 2-ms integration steps. For the proposed controller, five further stress combinations vary true lag, noise amplitude and measurement delay while retaining the fixed nominal observer lag and gains (Table~\ref{tab:stress}). The known 2-ms encoder delay is compensated by first-order extrapolation. All 96 tested cases pass the 1-mm peak and speed requirements in each stress scenario; worst observed shaft speed is 1444.3 rpm, below 1800 rpm. These results establish numerical tracking performance for the stated plant and tested disturbances, not a hard continuous-time speed guarantee.''',r'''We compared the proposed controller with a conventional fixed-drag PI-D controller. Both were tested on the same 64 mechanical uncertainty vertices and 32 interior samples, using a fixed random seed. The integration step was 1 ms for the reported results. Five additional tests changed the plant force-response lag, measurement-noise amplitude, and encoder delay while leaving the controller gains and nominal observer model unchanged (Table~\ref{tab:stress}). The proposed controller met the 1-mm peak-error target in all 96 nominal cases and all 480 stress cases. The maximum simulated shaft speed was 1,438 rpm, below the motor's 3,000-rpm rated speed.''','feedback comparison')
rep(r'''\begin{table}[t]
\centering\caption{Worst tracking results, 96 cases at 1 ms, nominal 20-ms lag}\label{tab:track}
\begin{tabular}{@{}lrrr@{}}\toprule
Controller & Peak (mm)&RMS (mm)&1-mm passes\\\midrule
Fixed PI-D &38.94&6.73&0/96\\
Fixed high-gain PD &666.34&345.55&26/96\\
Adaptive governed &0.626&0.015&96/96\\\bottomrule
\end{tabular}
\end{table}
The fixed high-gain governor can underestimate propulsion demand and accumulate tracking lag; increasing feedback gain alone is therefore insufficient for this design. The adaptive controller retains its nominal gains across the stress tests; the worst 2-ms peak is 0.630 mm. The model's absolute mechanical shaft-work estimate includes the assumed brush demand and internal resistance; it is not measured electrical energy or cleaning yield.
\begin{table}[t]
\centering\caption{Additional feedback stress cases (96 plants per row)}\label{tab:stress}
\begin{tabular}{@{}rrrrr@{}}\toprule
Lag (ms)&Noise ($\mu$m)&Delay (ms)&Peak (mm)&Passes\\\midrule
15&20&0&0.560&96\\
25&20&0&0.700&96\\
30&20&0&0.806&96\\
20&50&2&0.643&96\\
25&50&2&0.736&96\\\bottomrule
\end{tabular}
\end{table}''',r'''\begin{table}[t]
\centering\caption{Tracking results at 1-ms integration step (96 cases: 64 vertices and 32 interior samples)}\label{tab:track}
\begin{tabular}{@{}lrrr@{}}\toprule
Controller & Worst peak (mm)&Worst RMS (mm)&Passes\\\midrule
Fixed-drag PI-D &38.94&6.15&0/96\\
Encoder observer + drag estimate &0.619&0.015&96/96\\\bottomrule
\end{tabular}
\end{table}
\begin{table}[t]
\centering\caption{Held-out feedback stress tests (96 cases per row)}\label{tab:stress}
\begin{tabular}{@{}rrrrr@{}}\toprule
Plant lag (ms)&Noise ($\mu$m)&Delay (ms)&Peak (mm)&Passes\\\midrule
15&20&0&0.555&96\\
25&20&0&0.707&96\\
30&20&0&0.815&96\\
20&50&2&0.662&96\\
25&50&2&0.755&96\\\bottomrule
\end{tabular}
\end{table}
The fixed-drag controller misses the 1-mm target and exceeds the speed reference in part of the test set. The disturbance-estimating controller keeps all tested cases within the specified peak-error and speed limits. These are results from the stated reduced-order plant; they are not measured robot performance.
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/feedback_v12.pdf}
\caption{Encoder-based tracking results. Left: fixed-drag baseline versus the proposed disturbance estimator. Right: maximum peak error in the five held-out lag/noise/delay tests.}
\label{fig:feedback}
\end{figure}''','feedback tables and figure')
start=s.index(r'\section{Conclusion}')
new_tail = r'''\section{Conclusion}
The CAD audit identifies a 30:1 gearbox and shows why the motor options in the original report cannot meet the 10-m/min travel target. A catalog A6 servo provides a feasible reference operating point: at 30:1 and a 0.5-N\,m brush load, the modeled demand is 0.657 N\,m at 1,592 rpm. The shared-drive equations quantify how brush load changes the available traction and admissible gear ratios. Adaptive exchange retimes the 40-s reference path to 192.55 s with a same-grid numerical bound gap below 0.001\%; its main advantage over dense collocation is fewer constraint rows and a tighter bound, not lower runtime. The encoder-based controller meets the 1-mm peak-error target in 96 nominal simulations and 480 held-out stress simulations. The next prototype tests are motor and braking-resistor characterization, wheel--glass friction measurement, brush-load measurement, and instrumented step transitions. Cleaning efficiency and full-vehicle contact performance remain to be measured. The analysis scripts and source data are archived with the project \cite{repo}.
\bibliographystyle{IEEEtran}
\bibliography{references}

\clearpage
\onecolumn
\section*{Additional design illustrations}
The following earlier views are retained for comparison; the main analytical figures appear beside the relevant discussion in the paper.
\begin{figure}[!ht]
\centering
\includegraphics[width=.88\textwidth]{figures/alternatives/v2_force_and_step.pdf}
\caption{Earlier circular-wheel and sharp-obstacle model.}
\end{figure}
\begin{figure}[!ht]
\centering
\includegraphics[width=.88\textwidth]{figures/mechanics.pdf}
\caption{Earlier inclined-force model.}
\end{figure}
\begin{figure}[!ht]
\centering
\includegraphics[width=.47\textwidth]{figures/cad_side.png}\hfill
\includegraphics[width=.47\textwidth]{figures/cad_gearbox.png}
\caption{Alternative SolidWorks views: side elevation and gearbox.}
\end{figure}
\begin{figure}[!ht]
\centering
\includegraphics[width=.45\textwidth]{figures/gear_animation.jpg}\hfill
\includegraphics[width=.45\textwidth]{figures/belt_animation.jpg}
\caption{Animation frames: two-stage gearbox assembly and belt-driven brush-height adjustment.}
\end{figure}
\end{document}'''
s=s[:start]+new_tail
# The bibliography is patched separately.
p.write_text(s)
print('Wrote',p,'bytes',len(s))
