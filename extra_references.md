Reference 1:
- Github Repo 1: https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame
- Github Repo 2: https://github.com/subhamsaha1997/wargame/tree/main

---

Reference 2:

The most surprising results in your report

The strongest presentation is built around results that contradict what a regulator would expect. Below are the ten most counterintuitive ones in your latest version, ranked by how much they surprise, each with a suggested slide headline, the number to show, and the caveat to say out loud.
Tier 1: lead with these

"Checking everything is worse than checking the right thing"


    Intuition it breaks: a monitor that tests every hour for anomalies should be the safest choice.
    Finding: the optimal screen reduces 168 hours of data to one number, the estimated gain. The "check everything" omnibus test lets through 2.87× more worst-case gain (2.55× when both designs get the same total false-alarm budget).
        The penalty grows as T^{1/4}, so longer monitoring windows make blanket surveillance relatively worse.
    Why: the omnibus test spends its sensitivity on directions that earn the generator nothing.
    Caveat: these figures use the linear approximation of the payoff. On the true settlement payoff the certified advantage is about 1.40×, and it is still guaranteed rather than estimated (see #5).


"Detection alone barely deters"


    Intuition it breaks: a good detector keeps gaming small.
    Finding: at a tolerated detection probability of 0.8:
        The omnibus screen still allows ≥ 99.7% of the largest gain attainable anywhere in the report box.
        Even the best possible test allows ≥ 59%.
    Takeaway: statistics only tell you who to audit. The deterrence itself has to come from sanctions. This is the bridge from your detection section to your enforcement section.


"The dangerous violator is the quiet one"


    Intuition it breaks: fines should be set with large, blatant violations in mind.
    Finding: the violation that decides the required fine is small. It has only about a 13% alarm probability (gain ≈ 0.54σ_c ≈ 338 monetary units).
        Stronger enforcement pushes the violations that remain toward even stealthier sizes (Proposition 4).
    Takeaway: tougher enforcement can make the remaining violations harder to see. Present this as a change in which violations survive, not as an increase in harm.


"Deviations that earn nothing are the most dangerous"


    Intuition it breaks: a deviation that earns nothing is harmless.
    Finding: overstating in uncongested, loss-making hours earns zero, but it pushes the other test's score down by 21.6 standard deviations. That chance of the other alarm firing drops below 10⁻¹²².
        Raising an alarm on either test is therefore no stronger than using one test alone.
        The required fixed fine rises from 3,036 to 4,048 monetary units (+33%), and the proportional-only fine multiple from 19 to 39.
    Policy point: a monitor must also screen or audit deviations that look harmless.
    Your best single slide: the sharp opposite-tail shift is a striking number, and it is very hard to see in advance.

Tier 2: strong supporting results

"The approximation exaggerates the advantage, but the advantage survives"


    The linear advantage of 2.87× shrinks to 1.40–1.41× on the true payoff, because a generator's allocation saturates.
    The gap stays certified: the aligned screen permits 1,407 versus at least 1,975 for the omnibus screen, at least 28.7% less worst-case gain.
    The aligned screen is also certified to be within 1.21× of the best possible test on the true payoff.
    Why it matters: this is your honesty slide. It shows the approximation was tested against the true payoff, not just assumed to match it.


"Better meters make a missed hour relatively worse"


    Intuition it breaks: improving measurement fixes everything.
    Finding: the monitor's two kinds of weight error behave differently.
        Over-weighting hours costs a bounded factor (1.214).
        Missing one profitable hour opens a gap that does not shrink with better measurement.
    The twist: at today's 5 MW noise, omitting hour 56 actually lowers the worst-case gain slightly, because the rest of the score is renormalized.
        At 0.001 MW noise, the missed hour allows 31.6 versus 0.31 for a correctly weighted screen, roughly 100× more.
    Message: telemetry investment must go together with getting the congestion regime right.


"Correct weights can still be fooled"


    Finding: withholding in hour 20, offset by a payoff-neutral overstatement in hour 21, gains 88.07 monetary units while the joint alarm stays at its false-alarm level (0.0497).
        The omnibus test catches it only 28% of the time.
    Caveat: this depends on settlement not charging for the offsetting shortfall. Imbalance pricing closes the channel, which is itself a policy recommendation.


"A perfect meter can be completely blind"


    Finding: with a co-located battery, a perfect meter on the combined output cannot see a reallocation between generator and battery worth 70.27.
        Adding a separate generator meter makes the gain detectable: the frontier is 45.40, falling to 27.49 as that meter gets more precise.
    Message: what matters is measuring the right quantity, not measuring it more precisely. This connects naturally to the Rockaway co-location case.

Tier 3: brief mentions or backup slides

"A tolerance band is just a lower false-alarm level that also legalizes some gain"


A tolerance band produces exactly the same test as lowering the false-alarm level. The only extra thing it does is make τ‖c‖₁ of gain per window legal. Regulators usually think of tolerance bands as protecting honest participants.

"Real penalties are far below what proportional fines would need"


    A deterrent fine set only as a multiple of the gain would need to be 19–39× the gain.
    The FERC Rockaway case imposed civil penalties of roughly 0.3× the disgorgement.
    Random audits without an alarm help a lot: raising their probability from 0 to 0.1 cuts the required fixed fine by 57% (5.61 → 2.41).
    The deterrent fine also scales with measurement noise: halving the noise halves the fine when the cap is fixed in normalized units. Better telemetry can stand in for heavier penalties.
    Caveat: this is one case, used as an illustration, not a calibration.

Suggested slide order

    Motivation: the Rockaway case, then Table 1, where the same generator has opposite incentives in two operating regimes.
    #1: checking everything loses.
    #5: the advantage survives on the true payoff.
    #2: detection alone doesn't deter.
    #3 and #10: the quiet violator, and the gap between required and actual fines.
    #4: deviations that earn nothing defeat two-sided alarms.
    #6 and #7: missed hours and cancellation.
    #8: the battery, where measuring the right quantity matters.
    Scope and next steps.

---

Reference 3:

I found no fatal errors. The derivations hold up, and almost every number I could recompute from the stated formulas matches. What's left is a short list of internal inconsistencies, places where an assumption isn't stated, and some notation and wording cleanup. I also checked the EnergyAustralia facts against the AER's own release. They match, and the release adds context the model section should use.

## What I checked and found correct

| Item | Check | Result |
|---|---|---|
| Table 1 energy/power | 108.6/71.5 = 1.519; 190/121.8 = 1.560 | ✓ |
| §3.4 entry example | 95−80 = 15 after award; 95−100 = −5 before award | ✓ |
| §4.2 offer payoff | lowering the offer to v gains (f−a)(b−v) | ✓ |
| §4.3 condition (7) | honour the reservation if t+θ_w f ≥ m | ✓ (but see units below) |
| Table 8 differences | 593.07; 1,342.68; 90.11−133.03 ≈ −42.91 (rounding) | ✓ |
| C1 subsets | 31 nonempty subsets × 60 days = 1,860; 596.76/5 = 119.35 | ✓ |
| §5.2 example | export 7.5 → 9 MW, gain 60; with K = 25, export 10 and no gain | ✓ |
| Eq. (9) slopes, concavity, tangent bounds | both regimes and both one-sided derivatives | ✓ (but see formatting below) |
| §6.1 multiple windows | 180 × 0.05 = 9 flags; P(at least one) ≈ 1−10⁻⁴ | ✓ |
| Prop. 1 | level, power formula, extremal point δ*, Neyman–Pearson matching bound | ✓ |
| 2.486 / 4.97 MW | z₀.₉₅ + z₀.₈ = 2.4865; 49.73/10 MW | ✓ |
| Omnibus 7.141 | noncentral χ² with 168 degrees of freedom gives √λ ≈ 7.14; ratios 2.872 and 2.549 (at α = 0.025) | ✓ |
| T^{1/4} rate | λ ∝ √T | ✓ |
| Exact-payoff ratios | 1,975.21/1,407.48 = 1.403; 1,981.39/1,407.48 = 1.408; 1,407.48/1,164.62 = 1.209 | ✓ |
| Table 9 | 0.380/0.313 = 1.214; 1,564.82/5,000 ≈ 0.313 | ✓ |
| Cone/KKT and Appendix A closest means | constrained maximum, score variance, "iff Σc ≥ 0" | ✓ |
| §6.5 | 27.49/45.40 means a 39.4% reduction | ✓ |
| §7.2 fine | maximum of μ(1/Φ(μ−1.645)−1) is 3.472 at μ = 0.537, with β = 13.4%; thresholds 19 and 39; 6.43 | ✓ |
| Table 10 | uniform rates 12/16, 12/19, 12/22, 12/32; p_A ≈ 0.993, 0.725, 0.382; p_N ≈ 0.108 at fine 4 (15.28%); grid step 0.0005 | ✓ all rows |
| Cross-consistency | fine 7 (normalized 3.5) > 3.472 > fine 4 (normalized 2), so the alarm-only infeasibility at fine 4 is correct | ✓ |
| Data counts | 324×291 = 94,284; 313×24 = 7,512; 339 days×24 = 8,136; 30×288 = 8,640 | ✓ |

## Substantive fixes (do these first)


*Table 8 has two fleet numbers with opposite signs.* The SOC-floor row gives "fleet −42.91", and the next row gives "fleet operating margin change 72.94". Say what each one contains (net of charges or transfers, or operating margin only). Otherwise it reads as a contradiction. Also add the paired interval for the peer loss; the text mentions it but the table leaves it out.
*§6.3 bound is logically inconsistent.* The optimum is reported as "1,164.62–1,407.49" while the aligned test, which is itself a feasible test, achieves 1,407.48. The upper bound can't be above an achieved value. Report [1,164.62, 1,407.48], or state the solver tolerance.
*Eq. (5) doesn't match the benchmark's wind-only charging.* Under c_t ≤ g_t, downward capability also needs g_t inside the min. Either add it or say Q⁻ is for grid charging only. It doesn't affect the upward-only experiments.
*Proposition 1 hypotheses.* Add q̄ ∈ (α,1) and τ ≤ δ̄ on supp(c), so that δ_τ ∈ D₀. Also note that Σc ≥ 0 is sufficient but not necessary, since δ* ∈ D is assumed anyway.
*§7.2 finiteness condition.* "The opposite inequality" should be "(1+θ)p_A ≥ 1". In the equality case the fine is still finite: μ times a Gaussian tail goes to 0.
*§7.3 versus Table 10: the sanction definition.* The LP text calls S_j(a) a "fixed sanction", but Table 10 implicitly uses S = G + f₀. That is what makes the uniform rate max G/(G+f₀). State this in the caption.
*§4.3 units.* m is "per MW per interval" while f is $/MW/h, and the units of t aren't stated. Normalize all three to the same interval.
*Appendix B.* If s_min > 0, B_i should be s_min + H_i/η_d. Otherwise state that s_min = 0 in the archived code.
*Two different hypothetical Anchor line ratings.* 0.6 × 262.9 = 157.74 MW (§4.1), but §4.4 uses 156.95 MW. Explain where 156.95 comes from, or reconcile the two.


## Clarity and precision fixes


*Eq. (9) formatting:* "M+KL/(q+L)²" reads as a sum. Write (M)₊·KL/(q+L)². The pseudoinverse "+" in §6.5 has the same problem.
*§6.3 cone example:* "reduces the frontier from 2.292 to 1.492" should say that 2.292 is the invalid unconstrained formula value, and in what units.
*§6.4:* state the ε that produces the 1.214-fold envelope.
*§7.2 restricted-support union (19.115 / 4.824):* state the implied honest alarm rate (Λ₀ ≈ 4.97%).
*Table 3 Wallgrove:* 208,795 samples at 98.1% coverage implies about 739 days, not all of 2021–23. Give the exact start date.
*Table 3 hubs:* the text says "15 points" but also "across five hubs". Clarify which are hubs and which are zones.
*Notation overloading:* symbols are reused heavily. The main ones:
G: gain and monitor information
c: charge power and gain weights
d: discharge, verification success, direction and deficiency
m: forgone margin, requested export and remaining audits
t: time and compensation
p: price and audit probabilities
w: withholding, windows and score vector
H: headroom and observation matrix
L: relaxed set and rival claims
V: violation indicator and value function
D: deficiency metric and feasible set
z: public information, quantile and state
θ: proportional multiplier and wind share θ_w



  Add a disambiguation note, or rename (for example κ for compensation, 𝒪 for the observation matrix).

*Citations:* write "195 FERC ¶ 61,019" and "¶ 61,016". Add sources for the German scarcity-price finding (October 2025) and for the closed FERC inquiries; neither has a citation now.
*Typos and wording:*
"notestablish" (§4.4) needs a space.
"it does not explain those percentages of actual misconduct" should become "these percentages do not describe actual misconduct".

*§2.1:* the facilities are in ERCOT, but the registration distinctions are given in CAISO terms. Add ERCOT's treatment of co-located resources, or say why CAISO's is used.


## EnergyAustralia: what the AER release confirms and what to add

*Confirmed:*

10 infringement notices totalling $750,000, released 11 November 2026. [1]
Five breaches of clause 4.9.8(a) (dispatch compliance) and five of clause 4.9.8(d) (ability to fulfil FCAS offers). [1] This matches your "five offer-capability and five dispatch-compliance".
The batteries were Ballarat, Gannawarra, Darlington Point and Riverina. [2] This matches Table 4.


*Worth adding, because it bears on the model:*

*How the breaches came to light.* *The alleged breaches came to light after AEMO requested frequency control data from market participants following the February 2024 Victorian storms.*[3] They were found through an event-triggered data request plus a self-report, not through routine screening. That supports your point that R ≤ Q_market does not imply R ≤ Q_true.
*Repayment.* *EnergyAustralia has also repaid AEMO the money it received to provide the services.*[3] This maps onto your split between settlement recovery and sanction (S includes "eligible recovery not already counted").
*The company describes the problem differently from the AER.* Its spokesperson said the batteries *were at times offered into the frequency control ancillary services (FCAS) market with less capacity than they could actually deliver*[2]. The AER's wording is a failure to be able to fulfil offers. Cite the AER's wording for the legal characterization, and note that the two accounts differ.
*Count of FCAS cases.* This is *the AER's fourth enforcement outcome relating to FCAS since 2019*[4], and Table 2 covers three of the four (Hornsdale, AGL, EnergyAustralia).
*AGL context.* Reporting describes AGL's 2023 outcome as $6 million racked up by AGL Energy in 2023 from FCAS breaches between 2018 and 2020 by its fleet of coal plants**[2]. Consider adding that to Table 2.


## What I couldn't verify

These depend on your repositories or on sources I didn't fetch:

the 60-day optimization outputs (Table 7, the 75–81% shares, percentiles);
the five-owner and C1 results, Figure 14 and the AUCs;
the Wallgrove calibration figures;
the FERC counts (3,936 / 69 / 22) and the FERC 2024/2026 case details;
the MASS v7 50 ms requirement;
the 2.292/1.492 and storage-frontier (45.40/27.49) computations, beyond their internal ratios.


Appendix C says only the scalar fine, the power curves and the LP were recomputed. Every check I could make on those three matched.

Citations:
[1] https://www.aer.gov.au/publications/reports/compliance/energyaustralia-alleged-breaches-national-electricity-rules
[2] https://reneweconomy.com.au/big-three-utility-cops-fine-for-failing-to-deliver-essential-grid-services-from-fleet-of-big-batteries/
[3] https://esdnews.com.au/regulator-fines-energyaustralia-for-alleged-fcas-failures/
[4] https://www.aer.gov.au/news/articles/news-releases/energyaustralia-fined-750000-alleged-failure-provide-grid-stability-services
EnergyAustralia: Alleged breaches of the National Electricity Rules | Australian Energy Regulator (AER)EnergyAustralia has paid 10 infringement notices totalling $750,000 for alleged breaches of the FCAS obligations under the National Electricity Rules.Australian Energy Regulator (AER)Big-three utility cops fine for failing to deliver essential grid services from fleet of big batteriesEnergyAustralia becomes latest big-three Australian utility to be hit with fines from the AER for failing to deliver essential grid services, in this case from its big batteries.Renew Economy