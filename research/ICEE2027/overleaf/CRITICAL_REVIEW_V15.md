# Full technical critique and V15 revision record

## Executive assessment

V14 was not yet a defensible conference submission. Its main weakness was not writing quality alone: the paper mixed an internal engineering audit, actuator selection, obstacle-contact screening, path retiming, and feedback control without a sufficiently clear scientific through-line. It also contained several consistency problems that affected the credibility of the numerical claims.

V15 reframes the work around one coherent problem: **motion planning for a PV-cleaning robot whose traction and brush loads share a drivetrain**. It removes internal project-history narration, corrects the actuator basis, applies force reserves consistently, makes the path coordinates explicit, and replaces the unfair controller comparison. It is now a substantially stronger simulation-based design paper. It is not an experimentally validated robot paper; that distinction must remain explicit.

## Critical findings and corrections

| Severity | V14 finding | Why it mattered | V15 action |
|---|---|---|---|
| Critical | The abstract described STEP-file inspection, a count of 36 catalog motors, and why earlier motors did not work. | This is project provenance, not a research contribution. It made the paper sound defensive and internally focused. | Removed that narrative throughout. The abstract now leads with the shared-drive problem, method, quantitative results, and model limitations. |
| Critical | The manuscript sized around a 400-W, 1.27-N m servo even though the project assembly contains the 750-W A6M80 motor family. | The motor basis was inconsistent with the physical design being described. | Rebased the design on the 750-W, 2.39-N m A6M80-750H2B1-M17 brake-equipped candidate and the A6-750RS drive. Manufacturer data are cited. |
| Critical | The robust torque interval was 0.7--1.0 N m without explaining its relationship to the motor rating. | Readers could not distinguish rated torque from an assumed usable-torque floor. | The uncertainty interval is now 0.7--2.39 N m. The 0.7-N m floor is explicitly labelled a conservative stress assumption, not a measured derating curve. |
| Critical | The 3% force reserve was applied in the feedback reference but not consistently in the offline retiming results. | The reported path and control results did not use the same force envelope. | V15 applies the 3% reserve to both traction and motor-force capacity in the offline path study and controller. Retiming and baseline results were recomputed. |
| Critical | The old controller comparison placed an unconstrained PI-D baseline against a proposed controller with a speed governor and force constraints. | This was not an apples-to-apples comparison. | The baseline is now a fixed-midrange-drag second-order observer. It uses the same PD gains, preview, speed governor, force saturation, and 3% reserve as the augmented-state observer. |
| Critical | The old stress-test statement implied the 1-mm target was met across all stress cases. | The updated reserve and actuator envelope do not support that claim. | V15 reports 0.704 mm worst-case nominal peak error, but a 1.152-mm worst case at 30-ms plant lag. The paper explicitly reports the 80/96 pass count in that stress case. |
| High | The workspace path vector and coordinate units were insufficiently explained. | A reader could not tell which axis was constrained by the shared drivetrain or how angular units were handled. | V15 defines `q=[x,z,theta]`, gives the units, distinguishes the longitudinal drive axis from auxiliary kinematic axes, and adds a workspace-path figure. |
| High | Offline path-retiming limits and the stricter closed-loop reference limits were conflated. | The 0.1667-m/s offline limit and 0.14-m/s feedback reference appeared inconsistent. | V15 explicitly separates the offline design limits from the slower feedback reference (`Vx=0.14 m/s`, `Ax=0.08 m/s^2`). |
| High | The step-contact and lateral-offset analysis was inserted into the same narrative as continuous path retiming, despite not being integrated into the path planner. | It diluted the paper's main contribution and invited reviewers to expect a full hybrid contact model. | The step screen is retained as a supplementary engineering note; the main paper is focused on shared-drive sizing, path retiming, and longitudinal feedback. |
| High | The 30:1 ratio was discussed only at the 0.5-N m brush-load point. | The design margin at higher brush torque was hidden. | V15 adds the 0.6-N m sensitivity and a 35:1 (`5 x 7`) redesign candidate. At the 0.7-N m usable-torque floor, 30:1 fails at 0.6 N m while 35:1 restores the force margin. |
| High | The braking discussion did not distinguish holding brake from regenerative braking. | This can lead to unsafe or incorrect motor/drive selection. | V15 identifies the 3.2-N m motor holding brake separately from the drive's 50-ohm, 50-W braking resistor and checks the 19.4-W gravity-driven descent power. Thermal duty remains to be tested. |
| High | The numerical comparison used stale or inconsistent constraint data. | The solver comparison could not be reproduced from one consistent parameter set. | V15 recomputes the path, fixed-collocation, and reachability results with the same reserved envelope. |

## Detailed review

### 1. Research framing and novelty

The strongest research question is the coupling between wheel traction and brush torque when both loads are supplied by one motor. That is specific, technically meaningful, and supported by the drivetrain equations. The adaptive polynomial-extrema exchange is useful as a numerical implementation, but it should not be presented as a new general solution to time-optimal path parameterization. The paper now positions it as a continuous-cell enforcement strategy for this robot-specific force envelope.

The main claim should be the integrated formulation and its engineering consequence: a brush-load change can make the current gear ratio infeasible under a conservative torque floor, and the path planner must respect the resulting force bound. The solver comparison is supporting evidence, not the whole novelty claim.

### 2. Motor and drivetrain selection

The 750-W A6M80 motor is the more coherent actuator basis for the assembly. Its nameplate point is 2.39 N m at 3,000 rpm, and the brake-equipped variant provides a 3.2-N m holding brake. The A6-750RS drive is rated at 5.5 A continuous and 16.9 A maximum output. Its built-in resistor is 50 ohm/50 W, with 22.41 J maximum capacitor absorption.

At 30:1 and 0.5 N m aggregate brush torque, the factored motor requirement is 0.657 N m at 1,591.5 rpm, or 109.6 W. This is a modest fraction of the 750-W nameplate rating. The 0.7-N m floor is therefore a deliberately severe usable-torque stress case; it is not a manufacturer thermal curve. It must not be described as a measured derating.

The 30:1 drive has adequate force capacity for the 0.5-N m brush scenario. It does not have adequate force capacity for 0.6 N m at the 0.7-N m floor. A 35:1 candidate (5:1 first stage and 7:1 wheel stage) restores feasibility and still keeps motor speed below rated speed. This is a genuine design result. It is not a drop-in CAD change: with a module-2, 18-tooth pinion, a 126-tooth gear gives a 144-mm center distance, compared with 126 mm for the 108/18 6:1 stage.

The brake-equipped B1 motor is longer than the non-brake A1 variant (128.8 mm versus 94.6 mm in the manufacturer's drawing). The motor mount and clearance therefore require a packaging check. The RS drive does not include STO; a separate safety circuit is required. The 220-VAC supply also means the evaluated drive is tethered or inverter-fed; a battery/inverter energy architecture is outside this paper's scope.

### 3. Mechanical model

The shared-drive equation is now explicit about the brush take-off occurring after the first reduction and before the second. The model separates external glass resistance from internal drivetrain resistance and applies the design factor to both load branches. This is the right structure for the stated topology.

The model remains reduced-order. It assumes quasi-static normal load, constant Coulomb friction, a fixed efficiency, symmetric motoring/braking capacity, and no dynamic load transfer. Brush torque is represented by a constant aggregate value. These assumptions are now stated. The paper should not imply that the model predicts wheel slip or detailed brush-contact dynamics.

### 4. Gear-ratio window and design decision

The nameplate-based ratio interval is 5.98--56.55 for the 0.5-N m brush-load and 0.2-m/s^2 sizing case. Under the 0.7-N m usable-torque floor, the lower ratio bound rises to 28.17 for 0.5 N m brush torque and 31.54 for 0.6 N m. This is the most actionable design insight in the paper: 30:1 is conditional on brush torque remaining near 0.5 N m; 35:1 is the more conservative candidate if the brush torque can reach 0.6 N m.

The paper correctly labels the 35:1 option as a packaging redesign. It should not be described as already built or physically verified.

### 5. Path parameterization

The retiming method is technically coherent: squared path rate makes the speed constraints and the polynomial acceleration constraints affine in the grid variables; degree-two Bernstein coefficients provide a sufficient continuous-cell acceleration bound; and the adaptive exchange adds constraints at exact polynomial extrema. The Frank--Wolfe gap is used as a numerical lower bound for the discretized convex problem.

The paper now qualifies the bracket correctly. It is a floating-point numerical bracket for the selected piecewise-affine grid, not an exact-arithmetic certificate for the unrestricted continuous-time problem. It also reports the actual trade-off: adaptive exchange uses fewer rows and gives a tighter bracket than dense fixed collocation, but is slower in the measured run. The independent reachability baseline is explicitly described as a TOPP-RA-style implementation, not as the published TOPP-RA software.

The three workspace paths now have a common comparison table. The 28-, 40-, and 47-s references are retimed by 31.5%, 31.4%, and 34.8% relative to phase-wise dilation, respectively, with same-grid numerical brackets below 0.00005%.

### 6. Feedback-control comparison

The V14 baseline comparison was invalid because it did not share the proposed controller's governor and force envelope. V15 replaces it with a fixed-midrange-drag second-order observer and a proposed augmented-state observer. Both use the same 35-s^-1 observer bandwidth, PD gains, preview, speed governor, force saturation, and 3% reserve. The baseline uses the midpoint 17.5 N of the 10--25 N resistance interval; it is a matched-gain ablation, not a claim to be the best tuned conventional controller.

The augmented-state observer achieves 0.704-mm worst-case nominal peak error over 96 mechanical cases. The fixed-drag baseline reaches 475.1 mm worst-case peak error and passes the 1-mm target in 16/96 cases. The comparison is strong, but a tuned PID/ADRC baseline would be an even stronger external benchmark if time permits.

The stress tests now expose the actual operating boundary. A 30-ms plant lag produces a 1.152-mm worst-case error, so the 1-mm target is not met in every stress case. This is a useful result: actuator lag must be identified, and the paper must not promise a universal 1-mm hardware guarantee.

### 7. Figures, structure, and writing

The abstract and introduction now start with the technical problem and contribution. The internal CAD provenance and motor-catalogue audit narrative have been removed. The main paper treats the 10-mm step as a separate local contact screen, not part of the continuous path-planning result; the 50-mm lateral offset still requires dynamic validation. Figures now show the robot layout, shared-drive torque flow, motor operating point, ratio window, workspace path, exchange convergence, and controller results.

The restored working manuscript has six IEEE-format body/reference pages and two additional illustration pages after the references. All nine current numbered figures appear in the relevant technical sections; the earlier drawings, CAD views and animation frames are retained at the end for author selection. The PDF compiles with no undefined citations or overfull boxes. Underfull-box warnings remain in a few short paragraphs but do not create visible layout defects.

## Remaining items before submission

1. Measure aggregate brush torque at the first-stage output over the actual brush-speed range, including startup and dirty-brush conditions. Clarify whether the quoted torque is per brush or the sum of both brushes.
2. Confirm the exact gearbox topology, stage efficiencies, and brush take-off shaft in the physical assembly.
3. Confirm the B1 brake-equipped motor fits. The brake variant is 34.2 mm longer than the non-brake variant. Check motor-mount, cable, and brush-support clearances.
4. Confirm the 220-VAC supply architecture, 24-V brake supply, external safety chain, and absence of integrated STO on the A6-750RS drive.
5. Measure wheel--glass friction and the driven-wheel normal-load fraction under actual robot mass distribution and brush loading.
6. Measure motor force-response lag. The simulated 1-mm target is sensitive to lag; the 30-ms stress case reaches 1.152 mm.
7. Measure the braking-resistor temperature during the longest descent and repeated stop/start duty. The 19.4-W gravity-power check is not a thermal test.
8. If the physical brush torque is near 0.6 N m, adopt and package-check the 35:1 alternative or use a verified continuous torque envelope above the 0.7-N m stress floor.
9. The present model does not dynamically torque-limit the auxiliary $z$ and $\theta$ axes. Their actuator mapping and torque limits should be identified if they are part of the claimed physical system performance.
10. A short hardware tracking experiment with external position ground truth is the highest-value evidence still missing.

## Publication positioning

The defensible claim is: **a simulation-based shared-drive sizing and force-constrained motion-planning study with encoder-based disturbance estimation**. Do not describe the robot as experimentally validated, and do not claim that the 1-mm requirement is met for all actuator-lag conditions. The strongest paper is the one that makes the 0.5/0.6-N m brush-load design boundary, the 30:1/35:1 ratio decision, and the actual tracking stress boundary explicit.

## Figure preservation and final consistency corrections

At the authors’ request, the working manuscript retains the original mechanical layout and CAD views in the body, the updated wheel–step analysis next to the mechanical model, and the earlier mechanical illustrations and animation frames after the references. The figure choices remain with the authors. Historical result plots remain in the source archive, rather than being mixed with updated numerical results. Third-party CAD publication permissions remain an author action. The abstract reports 96/96 nominal and 461/480 stress-test passes. The stale 777.4-mm baseline statement was corrected to 475.1 mm, consistent with the current CSV and table; nominal plant lag is 20 ms and the observer uses a 30-ms lag model.
