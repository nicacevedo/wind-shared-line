from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.dml.color import RGBColor
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import re, math

BASE=Path(__file__).resolve().parent; F=BASE/'figs'; EQ=BASE/'equations'; EQ.mkdir(exist_ok=True)
r=Presentation(); r.slide_width=Inches(13.3333);r.slide_height=Inches(7.5)
WHITE='FFFFFF'; INK='20262D'; MUTED='53606A'; BLUE='315B78'; GRAY='A2AAB0'; LIGHT='E2E6E9'; RUST='A65D32'
font='Aptos'; n=0; section=''; appendix=False

def color(h):return RGBColor.from_string(h)
def text(s,txt,x,y,w,h,sz=22,bold=False,c=INK,align=None,fontname=font):
    box=s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h));tf=box.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=Pt(0);tf.margin_right=Pt(0);tf.margin_top=Pt(0);tf.margin_bottom=Pt(0)
    for i,line in enumerate(txt.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.font.name=fontname;p.font.size=Pt(sz);p.font.bold=bold;p.font.color.rgb=color(c);p.space_after=Pt(5);p.space_before=Pt(0)
        if align is not None:p.alignment=align
    return box

def rule(s,x,y,w,c=LIGHT):
    q=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x),Inches(y),Inches(x+w),Inches(y));q.line.color.rgb=color(c);q.line.width=Pt(0.9)

def slide(title,sec,src='',notes=''):
    global n;n+=1;s=r.slides.add_slide(r.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=color(WHITE)
    text(s,sec.upper(),.65,.28,11.8,.27,12,True,BLUE)
    text(s,title,.65,.65,12.0,.95,32,True,INK)
    rule(s,.65,1.55,12.02)
    rule(s,.65,7.04,12.02)
    text(s,src,.65,7.11,11.45,.24,10,False,MUTED)
    text(s,str(n),12.1,7.08,.55,.26,12,False,MUTED,PP_ALIGN.RIGHT)
    if notes:s.notes_slide.notes_text_frame.text=notes
    return s

def takeaway(s,t,y=6.42):text(s,t,.68,y,11.98,.52,19,True,BLUE)
def bullets(s,items,x=.7,y=1.85,w=5.3,sz=23,step=.95):
    for i,a in enumerate(items):
        text(s,'•',x,y+i*step,.28,.45,sz,False,BLUE)
        text(s,a,x+.36,y+i*step,w-.36,step-.08,sz)

def img(s,name,x,y,w,h):
    p=F/(name+'.png') if not isinstance(name,Path) else name
    with Image.open(p) as im: iw,ih=im.size
    ratio=min(w/iw,h/ih);ww=iw*ratio;hh=ih*ratio
    s.shapes.add_picture(str(p), Inches(x+(w-ww)/2), Inches(y+(h-hh)/2), width=Inches(ww),height=Inches(hh))

def eq(s,latex,x,y,w,h,sz=27):
    p=EQ/(str(len(list(EQ.glob('*.png')))+1)+'.png')
    fig=plt.figure(figsize=(.1,.1),dpi=220);fig.patch.set_alpha(0);tx=fig.text(0,0,'$'+latex+'$',fontsize=sz,color='#20262d');fig.canvas.draw();bb=tx.get_window_extent().transformed(fig.dpi_scale_trans.inverted());fig.savefig(p,bbox_inches=bb.expanded(1.09,1.18),pad_inches=0,transparent=True);plt.close(fig);img(s,p,x,y,w,h)

def box(s,t,x,y,w,h,sz=19,fill='F5F6F7',line=LIGHT):
    q=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h));q.fill.solid();q.fill.fore_color.rgb=color(fill);q.line.color.rgb=color(line);q.line.width=Pt(.9)
    tf=q.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=Inches(.12);tf.margin_right=Inches(.12);tf.margin_top=Inches(.08);tf.margin_bottom=Inches(.08);tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    p=tf.paragraphs[0];p.text=t;p.alignment=PP_ALIGN.CENTER;p.font.name=font;p.font.size=Pt(sz);p.font.color.rgb=color(INK);return q

def arrow(s,x1,y1,x2,y2):
    q=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1),Inches(y1),Inches(x2),Inches(y2));q.line.color.rgb=color(MUTED);q.line.width=Pt(1.5)
    # small triangle arrowhead at end
    dx=x2-x1;dy=y2-y1
    a=s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(x2-.075),Inches(y2-.075),Inches(.15),Inches(.15));a.rotation=(math.degrees(math.atan2(dy,dx))+90)%360;a.fill.solid();a.fill.fore_color.rgb=color(MUTED);a.line.fill.background()

def table(s,headers,rows,x,y,widths,rowh=.65,sz=18):
    W=sum(widths);text(s,'',x,y,W,.1);rule(s,x,y,W,MUTED);xx=x
    for h,w in zip(headers,widths):text(s,h,xx+.08,y+.10,w-.15,rowh-.08,sz-1,True,BLUE);xx+=w
    y+=rowh;rule(s,x,y,W,MUTED)
    for row in rows:
        xx=x
        for v,w in zip(row,widths):text(s,str(v),xx+.08,y+.08,w-.15,rowh-.10,sz);xx+=w
        y+=rowh;rule(s,x,y,W)
    return y

def plot(s,name,headline,body,foot='',x=.55,y=1.78,w=8.1,h=4.45):
    img(s,name,x,y,w,h);text(s,headline,8.8,2.0,3.85,1.25,27,True,BLUE);text(s,body,8.8,3.36,3.8,2.65,19);takeaway(s,foot) if foot else None

# Main deck
s=r.slides.add_slide(r.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=color(WHITE);n=1
text(s,'WIND SHARED LINE RESEARCH',.72,.55,12,.4,14,True,BLUE);rule(s,.72,1.08,11.9)
text(s,'Strategic compliance in\nshared-connection wind and storage systems',.72,1.65,11.8,2.1,36,True)
text(s,'Economic incentives, statistical surveillance\nand budget-constrained enforcement',.75,4.18,11.7,1.2,26,False,MUTED)
text(s,'Research synthesis  |  8 December 2026',.75,6.62,11,.45,16,False,MUTED)
s.notes_slide.notes_text_frame.text='Research question: when is noncompliance profitable, what can be identified, and how can scarce investigations deter it? The deck combines evidence and conditional benchmarks, not one empirically solved market equilibrium.'

s=slide('Wind and storage can share one grid connection','1 / Motivation','Source: project interconnection review; Vortex-inspired conceptual system.', 'Vortex has documented shared POI; Anchor aggregate as-built constraint uncertain. The line is infrastructure, not a player. Separate legal entities and market IDs do not imply independent objectives.')
box(s,'Wind generation',.85,2.1,3.15,.75,22);box(s,'Battery storage',.85,3.45,3.15,.75,22);box(s,'Controller / shared POI',4.65,2.68,3.3,1.05,22);box(s,'Grid and market',8.65,2.68,3.55,1.05,22);arrow(s,4,2.47,4.65,2.98);arrow(s,4,3.82,4.65,3.42);arrow(s,7.95,3.2,8.65,3.2);box(s,'Monitor: reports, meters, audits',4.65,4.62,7.55,.82,21,fill=WHITE);text(s,'Physical limits, ownership and control rights are different things.',.85,5.77,11.4,.65,25,True,BLUE)

s=slide('The same capacity cannot always serve two purposes','1 / Motivation','Illustrative one-hour example; service assumed to require net export at the POI.', 'With a 100 MW line, 90 MW ordinary export and a 20 MW upward obligation, only 10 MW headroom remains. A compliant baseline must leave 20 MW headroom; curtail 10 MW in this simplified case. Battery-level response is not equivalent to POI response.')
text(s,'100 MW shared export limit',.85,1.89,11,.5,25,True)
for y,a,b,l in [(2.8,90,10,'Energy-first operation'),(4.22,80,20,'Preserve 20 MW reserve headroom')]:
 text(s,l,.85,y-.43,11,.38,20,True)
 for val,col,x in [(a,BLUE,0),(b,GRAY,a)]:
  q=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(.86+x*.112),Inches(y),Inches(val*.112),Inches(.66));q.fill.solid();q.fill.fore_color.rgb=color(col);q.line.fill.background();text(s,f'{val} MW',.86+x*.112,y+.16,val*.112,.36,18,True,WHITE,PP_ALIGN.CENTER)
text(s,'Ordinary export',.86,5.1,5,.4,19,True,BLUE);text(s,'Remaining headroom',6.35,5.1,5,.4,19,True,MUTED)
text(s,'Unavailable reserve can increase replacement costs and weaken reliability.',.85,5.75,11.6,.55,20)
takeaway(s,'Maintaining a commitment may require giving up energy sales.')

s=slide('These problems occur in real markets','1 / Motivation','Sources: FERC civil penalty actions 2024/2026; AER EnergyAustralia notices (2026).','The four examples motivate different parts of the model. See backup for all cases and legal status. These cases do not identify prevalence or intent in the modeled facilities.')
table(s,['Case','What went wrong or was alleged','Model implication'],[
('Arlington / McCoy','Controller priority at a shared connection; admitted tariff breaches.','Control and responsibility'),('Vista','Expected SOC and unsupported bids; no admission or denial.','Truthful capability and offers'),('Terra-Gen','Tariff breaches admitted; manipulation allegations neither admitted nor denied.','Post-award incentives'),('EnergyAustralia','Ten alleged offer/dispatch breaches; A$750,000 paid, not an admission.','Independent verification')],.68,1.78,[2.6,6.0,3.38],.88,18)
takeaway(s,'Reports, offers and actual responses are different obligations.')

s=slide('What do the data actually establish?','1 / Evidence','Source: empirical-evidence branch; EIA-860 2025; ERCOT disclosure records; Wallgrove.', 'The 60-day input profiles use HSL as a proxy, and West Hub prices as common input, not true site settlement. RTC+B transitioned on 5 Dec 2025; 2026 records are a different regime.')
table(s,['Evidence','What it tells us','What it does not tell us'],[
('Interconnection records','Equipment and infrastructure','Private rights or actual aggregate limit'),('Market records','Reports, prices, awards and dispatch','Independent true capability or intent'),('Historical-input simulation','Conditional economic incentives','What historical firms actually did'),('Synthetic experiments','Mechanisms and conditional guarantees','Empirical detection or enforcement rates')],.68,1.85,[3.0,4.4,4.58],.86,20)
takeaway(s,'Observed records and modeled counterfactuals must remain separate.')

s=slide('A market consistency check can miss the problem','1 / Evidence','Source: EnergyAustralia named-event replay; four unambiguous positive-award allegations.','Gannawarra date unresolved: excluded. Five-minute SCADA is not adequate to verify fast service response. Zero flags among these selected events is not a sensitivity estimate.')
table(s,['Event','Award (MW)','Computed availability (MW)'],[('Ballarat raise','30 / 30 / 30','30 / 30 / 30'),('Ballarat lower','28 / 30 / 30','28 / 30 / 30'),('Riverina 2','65','65'),('Darlington Point','25','25')],.8,1.85,[4,3,4.9],.72,22)
eq(s,r'R_t\leq Q_t^{\mathrm{market}}\quad\not\Rightarrow\quad R_t\leq Q_t^{\mathrm{true}}',1.35,5.6,10.5,.65,30)
takeaway(s,'The engine’s computed capability is not independent evidence of physical capability.')

s=slide('The operator’s decision problem','2 / Economic model','Source: common notation in final report, Section 3.','Actual award is determined by the market. Prices are exogenous in the price-taking benchmark. SOC evolves from actions; some equipment status is private and future uncertainty arrives later.')
text(s,'State and information',.75,1.83,5.5,.5,24,True,BLUE)
text(s,'Wind availability, stored energy, equipment status, prices, existing awards',.75,2.42,5.45,1.28,24)
text(s,'Operator decisions',6.75,1.83,5.55,.5,24,True,BLUE)
text(s,'Before award: report, reserve offer, bid (if modeled)',6.75,2.42,5.4,.9,22)
eq(s,r'(\ell_t,b_t^+,b_t^-,\rho_t)',7.1,3.29,4.7,.5,29)
text(s,'After award: generation, charge, discharge',6.75,4.06,5.45,.9,22)
eq(s,r'(g_t,c_t,d_t)',7.2,4.95,4.55,.5,29)
text(s,'Market clearing determines the awards; the grid issues instructions.',.75,5.82,11.7,.55,21,True,BLUE)

s=slide('Physical limits and legal obligations are different','2 / Economic model','Simplified equivalent-battery model; see report for product-specific response.', 'Hard constraints apply to realized operation, not requested exports. Legal compliance is a subset of physically feasible actions. A breach does not establish intent.')
text(s,'Physical limits',.8,1.88,5.65,.4,25,True,BLUE)
eq(s,r'0\leq g_t\leq W_t,\quad s_{\min}\leq s_t\leq s_{\max}',.85,2.54,5.55,.56,23)
eq(s,r's_{t+1}=s_t+\Delta t(\eta_c c_t-d_t/\eta_d)',.85,3.37,5.55,.55,23)
eq(s,r'-K^{\mathrm{imp}}\leq g_t+d_t-c_t\leq K^{\mathrm{exp}}',.85,4.19,5.55,.55,23)
text(s,'Power limits, operating modes and charging rights also apply.',.85,5.12,5.55,.7,19)
text(s,'Market obligations',6.75,1.88,5.65,.45,25,True,BLUE)
bullets(s,['Accurate prescribed reports','Supported reserve offers','Maintain accepted availability','Follow response instructions'],6.75,2.5,5.65,22,.78)
takeaway(s,'Noncompliance is physically possible but not permitted under the applicable rule.')

s=slide('The economic gain depends on the counterfactual','2 / Economic model','Illustrative monetary units; physical constraints unchanged.', 'The legal baseline includes nonparticipation before an award but not unilateral withdrawal after a binding award. When no compliant alternative exists, separate unavoidable deficiencies.')
eq(s,r'G(a)=\Pi(a)-\max_{a^{\prime}\in\mathcal{A}_C}\Pi(a^{\prime})',1.3,1.83,10.7,.8,34)
table(s,['Alternative','Profit'],[('Energy only','100'),('Accept reserve and comply','80'),('Accept reserve and deviate','95')],1.15,2.93,[8.0,3.0],.7,22)
text(s,'After award: +15',1.15,5.81,5.4,.45,25,True,BLUE);text(s,'Before award: −5',7.05,5.81,5.15,.45,25,True,INK)
takeaway(s,'A profitable deviation after award does not imply profitable entry.')

s=slide('Shared-line headroom can be costly','2 / Economic results','Source: core game reassessment, 60 common historical-input days per site.','K=60% wind nameplate (hypothetical), fixed upward award 20% battery power, 30-min duration, wind-only charging, 90% RTE, $10/MWh wear, half-full start/end minimum. Reserve revenue held fixed; no hardware limit relaxed. Gains interact; not additive.')
plot(s,'gain','75–81%','Line-only relaxation yields 75–81% as much gain as relaxing all three obligations. Hypothetical line: 60% of wind rating.','Conditional gains, not observed illicit earnings.')

s=slide('Congestion is not the only source of gain','2 / Economic results','Source: core reassessment; identical 60-day price and wind inputs.','Historical-price tight-line gains 3195/5652; nonbinding 873/1320. Flat prices tight line 2807/4595; flat nonbinding 0/0. This is not a general theorem about flat prices.')
img(s,'capacity',.55,1.77,7.6,4.6)
text(s,'With flat prices',8.42,1.99,4.2,.5,23,True,BLUE)
table(s,['Line','Anchor','Vortex'],[('Tight','2,807','4,595'),('Nonbinding','0','0')],8.25,2.7,[1.58,1.34,1.32],.71,16)
text(s,'USD/site-day. The battery can also face energy and power opportunity costs without a binding line.',8.42,4.98,4.08,1.15,19)
takeaway(s,'Scarcity can be temporal (energy) or physical (connection and inverter).')

s=slide('Operators can choose when to participate','2 / Economic results','Source: fundamental games and core reassessment; illustrative reserve price $5/MW·h.','The comparison is vs energy-only; fixed all-day block and flexible compliant offers. After acceptance, reducing an offer is not always permitted. Charge f>a dominates unsupported offer only under free adjustment, independent capability assessment, no other payoff effects.')
plot(s,'participation','Flexibility changes the baseline','A forced all-day award loses money in both benchmarks. Flexible compliant offers yield positive incremental profit.','Before award, an operator may abstain. After award, the commitment can bind.')

s=slide('Control rights and liability change behavior','2 / Economic results','Source: fundamental games; separate one-hour Vortex-inspired games, 60 days.','Reserve price $5/MW-h, deficiency charge $25/MW-h where applicable. Not a jointly optimized 24-hour SOC path. Wind honors capacity reservation if compensation t plus its effective liability share times charge exceeds forgone margin, tie-break specified.')
img(s,'liability',.55,1.81,8.1,4.5)
text(s,'Who controls the line?',8.85,2.0,3.8,1.08,26,True,BLUE)
text(s,'Wind’s incentive to honor a battery reservation:',8.85,3.17,3.75,.98,20)
eq(s,r't+\theta_w f\geq m',8.8,4.26,3.75,.65,28)
text(s,'Compensation + liability ≥ forgone margin',8.85,5.12,3.8,.92,18)
takeaway(s,'No shortage is not enough if useful reserve participation disappears.')

s=slide('Operational and reporting deviations differ','3 / Reporting and surveillance','Source: report Sections 4–5; distinct solved benchmarks.','Economic simulations relax a contractual operating requirement; statistical manuscript changes reports under a separate allocation payoff. Computing the fully optimized report-to-settlement map from the same dynamic operating model remains future work.')
text(s,'Operational deviation',.85,1.99,5.6,.48,26,True,BLUE)
text(s,'Change physical decisions',.85,2.67,5.55,.53,23)
eq(s,r'(g_t,c_t,d_t)',1.15,3.34,5.0,.57,28)
text(s,'Gain from using energy, power or line capacity for another purpose.',.85,4.18,5.55,1.13,23)
text(s,'Reporting deviation',6.9,1.99,5.55,.48,26,True,BLUE)
text(s,'Change submitted information',6.9,2.67,5.55,.53,23)
eq(s,r'\ell_t-\hat q_t',7.1,3.34,5.0,.57,28)
text(s,'Gain from changes to allocation, awards or settlement.',6.9,4.18,5.55,1.13,23)
takeaway(s,'They may interact, but their gains and verification evidence are not interchangeable.')

s=slide('How can a report change profit?','3 / Reporting and surveillance','Stipulated proportional allocation, not an asserted ERCOT market rule.','Actual available q=10 MW, rival claims L=10 MW, K=15 MW, one-hour net margin 40 per MW. Truthful allocation 7.5 MW; report 15 MW yields 9 MW. At nonbinding K=25 there is no overstatement gain. Formula includes saturation.')
eq(s,r'x(\ell)=\min\left\{q,\ell,\frac{K\ell}{\ell+L}\right\}',1.1,1.85,11.1,1.0,34)
table(s,['Report','Actual availability','Realized export'],[('10 MW (truthful)','10 MW','7.5 MW'),('15 MW','10 MW','9.0 MW')],1.0,3.05,[4.3,3.6,3.65],.78,21)
eq(s,r'G=40(9.0-7.5)=60',2.4,5.46,8.55,.65,34)
takeaway(s,'A reporting gain is induced by the allocation rule, not by the discrepancy alone.')

s=slide('Physical reconstruction helps, but remains imperfect','3 / Evidence and surveillance','Source: Wallgrove upload validation; training 2022, held-out complete days in 2023.','325 complete evaluation days; daily-end SOC error re-anchored at observed start SOC. Interval RMSE near 0.747 MWh. This is not independent incident truth or a calibration of the conditional Gaussian reporting error.')
plot(s,'wall','65% lower daily-end error','Calibration improves daily SOC reconstruction. Short-interval error and uncertainty remain.','This validates physical reconstruction, not violation-detection accuracy.',w=7.9)

s=slide('The monitor sees a noisy reporting discrepancy','3 / Reporting and surveillance','Conditional model from surveillance manuscript, Appendix B.','The truthful quantity is prescribed at report time. Joint conditioning on operator and monitor pre-report information is essential. Reference obtained after report, unaffected by report, error not observed in advance, known covariance. Gaussian assumption is not calibrated from Wallgrove.')
eq(s,r'\ell=\hat q+\delta,\qquad q^{\mathrm{ref}}=\hat q+e',.9,1.85,11.6,.86,32)
eq(s,r'v=\ell-q^{\mathrm{ref}}=\delta-e',.9,2.95,11.6,.8,34)
text(s,'For overstatement (reverse the sign for withholding):',.85,4.0,11.6,.42,23,True,BLUE)
eq(s,r'v\mid\delta\sim N(\delta,\Sigma)',.9,4.57,11.6,.65,32)
text(s,'Reference error is conditionally centered, report-independent and not known before reporting.',.85,5.53,11.6,.75,21)

s=slide('Gain uncertainty determines the detection frontier','3 / Statistical theory','Pure direction, known weights/covariance, zero tolerance, feasible least-favorable deviation.','The gain-aligned test rejects when cᵀv/σc>z1−α. NP bound at δ*=μ*Σc/σc gives matching lower bound if feasible and nonnegative. With tolerance add τ||c||₁ and verify extremal feasibility. Target 80% is a comparison parameter, not average detector sensitivity.')
eq(s,r'G=\mathbf{c}^{\top}\delta,\qquad \sigma_c=\sqrt{\mathbf{c}^{\top}\Sigma\mathbf{c}}',.9,1.85,11.55,.85,33)
eq(s,r'E^*=\sigma_c(z_{1-\alpha}+z_{\bar q})',.95,3.03,11.4,1.0,38)
text(s,'Largest gain that can remain at or below a chosen alarm probability, minimized over permitted tests.',1.0,4.35,11.3,.95,25)
text(s,'Known weights, zero tolerance, feasible extremal deviation. At 5% / 80%: 2.486.',1.0,5.69,11.5,.7,24,True,BLUE)

s=slide('The aligned screen helps beyond the linear surrogate','3 / Statistical results','Source: canonical synthetic 168-hour benchmark; manuscript Appendix K.2.','AR(1) correlation .7, reference SD 5 MW, same 5% single-tail comparison. Linear 1564.82 vs 4494.33; 2.87 ratio. Exact minimax bounded 1164.62–1407.49; aligned 1407.48; omnibus 1975.21–1981.39. Exact nonlinear minimax not solved. Equal system budget for both directions requires adjusted levels.')
img(s,'power',.55,1.76,6.25,3.95);img(s,'exact',6.88,1.76,5.85,3.95)
text(s,'Linear frontier: 2.486 vs 7.141',.75,5.77,6.1,.6,21,True,BLUE);text(s,'Exact evasion: 1,407 vs 1,975–1,981',6.9,5.77,5.65,.6,20,True,BLUE)
takeaway(s,'The gain-oriented advantage survives saturation, but is smaller.')

s=slide('Better precision cannot fix every blind direction','3 / Statistical results','Source: manuscript Table 2 / Appendix K.2; exact synthetic evasion values.','Monitor estimated weights need not equal true economic weights. Omitting one coordinate may reduce exact full-window evasion at coarse precision because of renormalization. At high precision omitted coordinate leaves a floor. Mixed signs can cancel two directional scores; broad monitoring complements aligned screens.')
table(s,['Reference SD','Correct weights','Conservative','One omitted'],[('5 MW','1,407.48','1,424.64','1,390.33'),('0.001 MW','0.313','0.380','31.559')],.85,2.02,[3.05,2.95,2.95,2.9],1.0,22)
text(s,'Two distinct risks',.9,5.03,5,.45,24,True,BLUE);text(s,'Weight error: imperfect value estimates.',.9,5.59,5.75,.72,21);text(s,'Missing direction: no score response, even as noise shrinks.',6.75,5.59,5.55,.72,21)
takeaway(s,'Broad checks complement gain-aligned tests.')

s=slide('Aggregate observations can hide component gains','3 / Observability','Source: canonical 24-hour fixed-mode synthetic example; surveillance manuscript Fig. 3.','Observation H=[I I]; a feasible reallocation (h,-h) is aggregate-null. With unequal component credits gain may be positive. Witness 70.27 is not a certified frontier. Battery 35 MWh, 4 MW, start/end 12 MWh, efficiencies .9 each. Aggregate SD .5 MW; generator SD .75/.30. Claims are not observed actual dispatch.')
img(s,'hybrid',.55,1.82,8.0,4.43)
text(s,'Same aggregate',8.83,1.99,3.75,.48,25,True,BLUE)
eq(s,r'H(h,-h)=0',8.7,2.67,3.95,.7,30)
text(s,'Different component credits can give different gains.',8.83,3.58,3.75,1.05,22)
text(s,'39% lower certified frontier with better component precision.',8.83,4.96,3.75,1.0,21,True,BLUE)
takeaway(s,'The measurement architecture must reveal the economically relevant quantity.')

s=slide('An alarm is not enforcement','4 / Generator–Monitor game','Source: final report Section 7; perfect or imperfect verification distinguished.','Monitor policy committed before operator acts. Audit after alarm/nonalarm; verification success may differ; adjudication is separate from screening. Ordinary settlements already counted in G. For full deterrence compare all feasible positive gains to the best permitted baseline.')
labels=['Policy\ncommitted','Report, offer\nand operation','Screen\nevidence','Audit and\nverify','Lawful\nconsequence'];xs=[.7,3.15,5.6,8.05,10.5]
for j,(l,x) in enumerate(zip(labels,xs)):
 box(s,l,x,2.15,2.12,1.1,19,fill='F5F6F7')
 if j<4:arrow(s,x+2.12,2.7,x+2.45,2.7)
eq(s,r'G(a)\leq\Pr(\mathrm{proof}\mid a)\,S(a)',.95,3.86,11.35,1.0,38)
text(s,'Gain ≤ probability of proving a breach × additional consequence',.95,5.18,11.4,.6,24,True,BLUE)
text(s,'Weak deterrence under risk neutrality, a fixed compliant baseline and no false sanctions or audit burden.',.95,5.93,11.5,.68,18)

s=slide('Which deviations are hardest to deter?','4 / Enforcement theory','Single-tail Gaussian benchmark; α=5%, alarm-only audits, perfect proof, gain recovery + fixed fine.','Normalize G/σc=μ. U=G−Λ[(1+θ)G+f0]. At θ=0, pA=1,pN=0 and μ∈(0,6], f0*/σc=3.472 at μ=.537, alarm .134. These are synthetic thresholds, not legal fine recommendations.')
plot(s,'fine','An interior deviation binds','The largest gain is not always hardest to deter. Here the binding deviation has only 13.4% alarm probability.','The 80% detection target is not the economically binding threshold.')

s=slide('Conditional audits can save investigation resources','4 / Enforcement results','Re-solved 11,901-point scalar LP; unit audit cost, α=.05, σc=2, perfect verification.','Gain intensities [.05,6], θ=0, recovery+fixed fine. Fixed f0 7: pA .99296, pN 0, compliant audit rate .04965, uniform .63158. Compliant-path expected cost; finite grid and fixed observation/sanction assumptions. No off-equilibrium or hard-budget guarantee.')
plot(s,'lp','4.97% vs 63.16%','At fixed fine 7, the least-cost conditional policy needs far fewer expected audits under compliance than uniform audits.','A solved restricted policy problem, not a calibrated real-market sanction.')

s=slide('Targeting is not invariably better','4 / Enforcement results','Source: policy-validation branch; finite response library and separate strategic scaling runs.','Archived discharge-equivalent deficiency index ηd sum of SOC gaps in one-hour benchmark, not actual undelivered energy. At coefficient 100, uniform 5.817 vs conditional 5.675; 400 uniform .710 vs 1.827. Static at 400=1.688. Scaling with fixed expected one audit/day, total capacity fixed.')
table(s,['Sanction coefficient','Uniform','Conditional targeting'],[('100','5.817','5.675'),('400','0.710','1.827')],.8,1.96,[4.5,3.5,3.85],.66,19)
img(s,'scale',.75,4.17,6.3,2.05)
text(s,'A fixed budget spread across more comparable targets can dilute coverage.',7.45,4.45,5.0,1.35,23,True,BLUE)
takeaway(s,'Policy quality depends on the risk information and strategic responses.')

s=slide('What can the monitor guarantee?','4 / Enforcement and scope','Source: inspection-game benchmark and report Section 7.','Expected budgets conditional on compliance differ from off-equilibrium or pathwise caps. At zero budget, profitable contemporaneous deviations cannot be deterred by current inspection if no retrospective/automatic consequence. Credible policy commitment needed under stated no-benefit audit assumption.')
text(s,'Expected audit budget',.85,1.99,5.5,.5,26,True,BLUE)
eq(s,r'\mathbb{E}\!\left[\sum_t A_t\right]\leq B',.9,2.72,5.4,.7,32)
text(s,'Solved: conditional full-deterrence LP for specified gain, proof and sanction model.',.85,3.72,5.6,1.4,23)
text(s,'Hard audit budget',6.88,1.99,5.5,.5,26,True,BLUE)
eq(s,r'\sum_t A_t\leq B\quad\mathrm{on\ every\ path}',6.82,2.72,5.55,.7,27)
text(s,'Remaining resources change future incentives. The full dynamic private-information game is not solved.',6.88,3.72,5.55,1.55,23)
takeaway(s,'Credible commitment, proof, participation and legal limits all matter.')

s=slide('What the research establishes','5 / Conclusions','Scope: historical observations + historical-input counterfactuals + conditional synthetic theory.','No historical prevalence, real-world detector calibration, optimal statutory fine or unified dynamic equilibrium claimed. Next: common exact reporting payoff, independent reference, joint measurement/policy, dynamic budget.')
text(s,'1',.86,1.89,.55,.65,32,True,BLUE);text(s,'Economic incentives',1.62,1.88,10.7,.45,25,True);text(s,'Shared capacity, binding commitments and control rights shape the opportunity to deviate.',1.62,2.42,10.72,.8,22)
rule(s,.85,3.18,11.7);text(s,'2',.86,3.39,.55,.65,32,True,BLUE);text(s,'Statistical identification',1.62,3.37,10.7,.45,25,True);text(s,'Gain uncertainty and observation architecture determine what can be identified.',1.62,3.93,10.72,.72,22)
rule(s,.85,4.71,11.7);text(s,'3',.86,4.92,.55,.65,32,True,BLUE);text(s,'Enforcement with limited resources',1.62,4.91,10.7,.45,25,True);text(s,'Informative screening can make deterrence less costly under credible verification and sanctions.',1.62,5.46,10.72,.8,22)
takeaway(s,'Next: connect the same physical payoff, independent evidence and policy game.')

# Appendix
s=slide('All enforcement examples: reports and operation','Appendix / Cases','FERC 2024 and 2026 civil penalty indexes; AER cases; final report Table 2.','Selected enforcement cases motivate distinct obligations. They are not a violation census.')
table(s,['Case','Status / mechanism','Model role'],[('Arlington / McCoy','Admitted tariff breaches; controller priority','Allocation'),('Vista','No admission or denial; expected SOC/unsupported bids','Reporting, offer'),('Sonoran / Crimson','No admission or denial; SOC and outage reporting','Report-time evidence'),('Rockaway','Admitted capability testing and derate/report breaches','Declared capacity'),('Terra-Gen','Tariff breaches admitted; manipulation allegations neither admitted nor denied','Post-award conduct')],.68,1.79,[2.55,6.3,3.15],.84,18)

s=slide('All enforcement examples: capability and pricing','Appendix / Cases','AER Hornsdale 2022, AGL 2023, EnergyAustralia 2026; Ofgem 2024.', 'AER EnergyAustralia notices published 11 November 2026, payment is not admission. Pricing case is outside the core model.')
table(s,['Case','Status / mechanism','Model role'],[('Hornsdale','Court finding under consent orders; contingency FCAS software/capability','Product response'),('EnergyAustralia','Ten allegations; offer capability and dispatch compliance','Pre/post-award duties'),('AGL','Court-established dispatch breaches; process problems','Inadvertent failures'),('Beatrice / Dorenell','Excessive constraint-bid benefits; maintained inadvertence','Pricing extension')],.68,1.83,[2.6,6.25,3.15],.87,18)
takeaway(s,'A breach does not by itself establish intentional misconduct.')

s=slide('Facility calibration and market regimes','Appendix / Data','Source: EIA-860 2025, PUCT 35077, ERCOT pilot and project archive.','Vortex shared POI documented; Anchor station-level relationship not proof of aggregate bottleneck. Same 60 common days and West Hub price path. HSL proxy not independent truth. RTC+B transition 5 December 2025.')
table(s,['Parameter','Anchor','Vortex'],[('Wind nameplate (MW)','262.9','350.2'),('Battery discharge (MW)','71.5','121.8'),('Battery energy (MWh)','108.6','190.0'),('Duration (h)','1.52','1.56')],.8,1.85,[6.3,2.8,2.8],.68,21)
text(s,'The 2025 operating inputs precede RTC+B; the March 2026 matched pilot follows the transition.',.85,5.63,11.7,.9,22,True,BLUE)

s=slide('Reserve capability is product-specific','Appendix / Physical model','Zero battery baseline, fixed wind output, sustained service h; permitted charging/import.','Nonzero baseline requires signed power and activated SOC trajectory; response speed and ramp limits matter. Net POI response differs from component power response.')
eq(s,r'Q_t^+=\min\left\{P^{\mathrm{dis}},\frac{\eta_d(s_t-s_{\min})}{h},K^{\mathrm{exp}}-x_t\right\}',.85,1.94,11.7,1.15,30)
eq(s,r'Q_t^-=\min\left\{P^{\mathrm{ch}},\frac{s_{\max}-s_t}{\eta_ch},K^{\mathrm{imp}}+x_t\right\}',.85,3.38,11.7,1.15,30)
text(s,'Power, stored energy and connection headroom may each bind. A battery-level response can be offset by wind curtailment.',.85,5.05,11.7,1.2,23)

s=slide('The distribution matters, not just the mean','Appendix / Economic results','Source: core reassessment; synthesis Fig. 8; 60 modeled days/site.','10th, median and 90th percentiles Anchor 776/2999/5223; Vortex 1282/5213/10370. No population inference. High-price days retained; archived exclusion/block sensitivity supporting.')
img(s,'distribution',.5,1.83,8.1,4.42)
text(s,'Median gain',8.8,2.18,3.7,.5,25,True,BLUE);text(s,'Anchor: $2,999/day\nVortex: $5,213/day',8.8,2.94,3.7,1.1,23)
text(s,'Conditional all-obligation relaxation; tight-line benchmark.',8.8,4.4,3.7,1.3,21)

s=slide('Multiplayer results depend on the allocation rule','Appendix / Economic results','Source: original main study_results.md; nico follow-up.','Original proportional rationing + artificial overflow fee, not C0 fixed rights or C1 redistribution. Approximate equilibrium via residual, not uniqueness. Focal relaxation results are conditional and peer interval spans zero.')
table(s,['Comparison','Mean daily operating margin / change'],[('Central planner vs fully informed owners','$61,950.65 vs $61,357.58'),('No rival requests vs aggregate information','$60,014.90 vs $61,357.58'),('Aggregate vs individual rival plans','$61,357.58 vs $61,357.58'),('Matched learning effect','−$2.85; paired 95% interval [−23.89, 14.42]')],.75,1.8,[6.1,5.85],.93,20)
takeaway(s,'Aggregate information suffices only under the stated allocation mechanism.')

s=slide('Statistical geometry and feasible deviations','Appendix / Statistical theory','Source: surveillance manuscript and synthesis Section 6.3.','Common blind ellipsoid from Neyman–Pearson bound; exact frontier under feasible least-favorable point. Cone-constrained example reduces 2.292 to 1.492. General closest-mean proposition requires disjoint compact convex sets, common covariance.')
img(s,'geometry',.6,1.83,6.3,4.65)
eq(s,r'\widetilde\sigma_c=\max_{d\geq0,\ d^{\top}\Sigma^{-1}d\leq1}\mathbf{c}^{\top}d',6.8,2.25,5.75,1.05,23)
text(s,'Constrain the alternative to feasible directions. The canonical equality needs a feasible extremal point.',6.85,3.68,5.7,1.6,23)
takeaway(s,'Physical information can improve a statistical guarantee without reducing meter noise.')

s=slide('Mixed signs and missed weights','Appendix / Statistical theory','Source: canonical synthetic examples; surveillance manuscript Figs. 2 and 6.','Mixed-sign example gives 88.07 exact gain at 4.97% joint directional alarm; omnibus 27.9%. Dependent on stipulated settlement. Omitted weight floor persists at high precision, not universal worsening at coarse precision.')
img(s,'mixed',.55,1.88,6.2,3.75);img(s,'weight_original',6.86,1.88,5.95,3.75)
text(s,'Directional cancellation',.75,5.84,5.8,.58,22,True,BLUE);text(s,'Missing economically relevant coordinate',6.9,5.84,5.85,.58,21,True,BLUE)

s=slide('Component measurements and storage trajectories','Appendix / Observability','Source: surveillance manuscript Fig. 3; separate experiment 55.','Claimed trajectories physically feasible in fixed-mode benchmark, not observed. Exp 55 uses 100 independent synthetic weeks, 4h windows, fixed aggregate-null alternative, mean alarms including zero windows 5.0/10.68/19.74/21.59 percent. Do not equate with canonical minimax frontier.')
img(s,'hybrid_original',.55,1.8,12.25,3.55)
text(s,'Terminal SOC alone can be uninformative when alternative trajectories preserve it. Intermediate or component-resolved measurements add information.',.85,5.48,11.7,1.0,22,True,BLUE)

s=slide('Least-cost deterrence: the restricted program','Appendix / Enforcement','Source: synthesis Section 7.2; fixed sanctions and finite feasible action library.','αj is the alarm probability of prescribed compliant action. If multiple legal actions, compare best legal payoff including audit burden or use conservative legal alarm cost bound. d common conditional on audit and action; split if alarm status changes success. Continuous separation and off-path budget needed for stronger claims.')
eq(s,r'\min_{p_A,p_N}\sum_j w_jk_j[\alpha_jp_{Aj}+(1-\alpha_j)p_{Nj}]',.8,1.95,11.8,1.0,30)
eq(s,r'd_j(a)S_j(a)[\beta_j(a)p_{Aj}+(1-\beta_j(a))p_{Nj}]\geq G_j(a)',.8,3.22,11.8,1.0,27)
eq(s,r'0\leq p_{Nj}\leq p_{Aj}\leq1\qquad\mathrm{for\ all}\ j,a',.8,4.49,11.8,.7,30)
text(s,'If the minimum exceeds the available equilibrium budget, full deterrence is infeasible within this policy and action class.',.85,5.65,11.7,.96,21)

s=slide('Sources and reproducibility','Appendix / Sources','Full source register, links and experiment definitions in the accompanying report.','Checkpoints retrieved 8 Dec 2026. Numerical curves for scalar LP and fine re-solved; remaining archived values replotted/transcribed. No independent raw-data rerun or comprehensive novelty proof.')
text(s,'Operating-game repository',.85,1.87,11.5,.45,24,True,BLUE);text(s,'alcohol-freeWhisky/colocated-wind-storage-wargame\nmain • nico • scale-audit • policy-validation • empirical-evidence',.85,2.46,11.5,1.2,20)
text(s,'Surveillance repository',.85,3.81,11.5,.45,24,True,BLUE);text(s,'subhamsaha1997/wargame\nmain • paper/numerical-section • paper/operational-storage',.85,4.42,11.5,1.15,20)
text(s,'Primary public sources: FERC, AER, Ofgem, ERCOT, EIA-860, PUCT, AEMO and Transgrid.',.85,6.04,11.5,.65,18,False,MUTED)

out=BASE/'Strategic_Compliance_Final_Slides.pptx';r.save(out);print('saved',out,'slides',len(r.slides))
