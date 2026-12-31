# Builds bq/index.html: CNR's price list (BQ) checked against the drawings, the report and its own arithmetic.
# Unit rates are left out on purpose, because the page is public. Uses build() from questions-page.py.
import importlib.util,os,sys
H=os.path.dirname(os.path.abspath(__file__));F=[f for f in('questions.py','questions-page.py') if os.path.exists(f'{H}/{f}')][0]
q=importlib.util.spec_from_file_location('q',f'{H}/{F}');Q=importlib.util.module_from_spec(q);q.loader.exec_module(Q)
R,C,D,B=Q.R,Q.C,Q.D,Q.B
G=[("a","Missing or too low","The price may go up.",[
("Adding error in the toilet bill",["The page total is RM3,850.",[B(190),B(191)]],["Its twelve lines add up to RM6,450.* The last seven lines were left out.",[B(190)]],"The full total should be RM2,282,772.40, which is RM2,600 more."),
("Steel mesh in the concrete road",["Not listed. The only steel is 6,000 kg of bars.",[B(185)]],["Two layers of BRC A10 mesh through the whole road, about 7,550 m².*",[D(14)]],"About 46 tonnes are not priced, roughly RM186,000.*"),
("Digging out pond 1",["180 m³, described as the existing earth drain. The wall item says it includes excavation.",[B(173),B(180)]],["The floor is at 14.50 m and the ground is 17.6 to 19.4 m. That is at least 3,200 m³.*",[D(9),D(13)]],"Ask CNR to confirm that the wall price really covers this digging."),
("Price of the L-shaped walls",["One price per metre covers concrete, steel, formwork and excavation.",[B(180)]],["The wall is 3.05 m high with a 2.45 m base, 200 mm thick. That is 1.06 m³ of concrete per metre.*",[D(13)]],"At CNR's own concrete rate, the concrete alone costs more than the full wall price.* The price looks too low."),
("Top part of the pond walls",["Not listed.",[B(183),B(184)]],["0.75 m of concrete is cast on top of both walls.",[D(13)]],"About 55 m³ of concrete plus formwork, roughly RM42,000.*"),
("Base under the 600 mm drain",["The lean concrete and stone are enough for about 1,000 m of drain.*",[B(183),B(184)]],["Every metre needs this base. The drawings show about 1,810 m.*",[D(14),D(5)]],"Short by roughly RM31,000,* unless the drain price already includes the base, as its heading says."),
("Digging for the drains",["933 m³.",[B(173)]],["At least 1,900 m³, even if every drain is only 0.6 m deep.*",[D(14)]],"Less than half of what is needed. Deeper drains need more."),
("Depth of the 600 mm drain",["0.6 m.",[B(180)]],["Varies, up to 1.8 m.",[D(14)]],"Deeper drain costs more per metre."),
("Steel covers for the sumps",["20 m².",[B(181)]],["The sump table lists 19 sumps with steel covers, about 35 m².*",[D(7)]],"Short by 15 m², roughly RM19,000.*"),
("750 mm scupper drain",["The base covers about 111 m.*",[B(183)]],["About 167 m.*",[D(7),D(9)]],"Short by about 55 m.*"),
("Cleaning the existing drains",["One small lump sum, for drains along the roadside.",[B(181)]],["Three drains, more than 600 m,* plus a culvert. The sediment is to be carted away.",[D(8),D(10)]],"The allowance looks far too small."),
("Pond 2",["Not named. The wall length fits a 10 m × 6 m pond.*",[B(180)]],["Labelled 10 m × 6 m but drawn about 30 m × 8 m.* It also has a weir, orifice, baffle wall and drying bed.",[D(8),C(87)]],"The larger pond needs about 44 m more wall.*"),
("Outlet of pond 1",["No line found for the pipes, weir or grating.",[B(180),B(181)]],["300 mm and 200 mm pipes, a 2 m weir and a perforated elbow with grating.",[D(13)]],"Ask CNR where these are priced."),
("Septic tank",["Only its concrete base is priced.",[B(183),B(188)]],["A ready-made 6 PE tank.",[D(15)]],"The tank itself seems to be missing."),
("Other work with no line in the list",["No line found.",[B(171),B(173),B(181)]],["Remove the rejected coal. Open up the orifice. Service the gravel filters. Repair the old concrete wall. Fill in the old earth drain. Build two drying beds.",[R(16),R(17),D(5),D(7),D(8)]],"Ask CNR if each one is included, and where."),
]),("b","Counted too high","The price may come down.",[
("Length of the 600 mm drain",["2,141 m.",[B(180)]],["About 1,810 m.*",[D(5),D(9),D(10)]],"Roughly RM83,000 too much.*"),
("Stone under the concrete road",["1,699 m³. Over 3,775 m² of road, that is 450 mm thick.*",[B(184),B(183)]],["300 mm thick. The heading in the price list also says 300 mm.",[D(14),B(184)]],"About 566 m³ too much, roughly RM57,000.*"),
("Box culvert",["124 m, size 1500 × 900 mm.",[B(180)]],["About 84 m,* labelled 900 mm.",[D(7),D(9)]],"About 40 m too much, roughly RM36,000.* The size also needs to be settled."),
("Stone under the ramp and the 1.2 m drain",["80 m³ for 80 m², and 46 m³ for 46 m². Both work out as 1 m thick.*",[B(183),B(184)]],["150 mm under the drain. The price list heading says 300 mm.",[D(13),B(184)]],"Roughly RM9,500 too much.* The area may have been copied as volume."),
("Pile joints and pile heads",["68 joints and 68 pile heads prepared.",[B(178)]],["408 m in 6 m lengths makes 34 piles of two lengths each. The same page cuts 34 pile heads.*",[B(178)]],"34 of each is enough. Roughly RM4,800 too much.*"),
("Toilet fittings",["80 m of 300 mm fascia board. One squat and two pedestal toilets, four basins.",[B(187),B(190)]],["The roof edge is about 20 m,* with 200 mm board. Three pedestal toilets, three basins.",[D(15),D(16)]],"Small sums, about RM1,200 for the board.*"),
]),("c","Priced, but not found on the drawings","Ask CNR what these are for.",[
("Piling",["34 piles,* RM55,800 for the whole bill.",[B(177),B(178)]],["No piles on any of the 17 drawings or in the report text.",[D(13),D(14),R(16)]],"Ask which structure needs piles, and for the soil test behind it."),
("150 mm plastic scupper drain",["200 m.",[B(180)]],["The scupper drain is a 750 mm concrete V drain.",[D(14)]],"It may be the same drain priced twice, or a different one not drawn."),
("Handrail",["150 m.",[B(181)]],["No handrail drawn at the pond, which is about 3 m deep. Its two edges add up to about 370 m.*",[D(9),D(13)]],"A safety point. Ask where the handrail goes and if 150 m is enough."),
("Gabion and check dams",["10 m³ of gabion. 6 m³ of check dam, to be removed when the work is complete.",[B(176),B(174)]],["No gabion drawn. Three check dams, shown without a detail.",[D(10)]],"Ask if the check dams are temporary or permanent."),
("The same quantity used again and again",["933 for drain excavation and silt fence. 467 for filling, two turfing lines and sand bags.",[B(173),B(174)]],["No turfing, silt fence or sand bag quantities on the drawings.",[D(5),D(7)]],"Different work rarely has the same quantity. Ask for the working."),
("Items that do not fit this proposal",["Fence for the surau, guard house, refuse centre and a basin for disabled users.",[B(171),B(188),B(190)]],["None of these are in CNR's proposal.",[R(16),R(17),R(18)]],"They may have been copied from another job."),
("Provisional sum",["RM50,000, with no explanation.",[B(165)]],["Nothing in the report explains it.",[R(40)]],"Ask what it is for."),
]),("d","These agree","No action needed.",[
("Multiplication and bill totals",["All 101 lines with a quantity and a rate multiply correctly.* The nine bills add up to RM2,280,172.40.",[B(165)]],["The report shows the same nine bills and total.",[R(40)]],"The only adding error found is in the toilet bill, no. 1 above."),
("Area of the concrete road",["3,775 m².",[B(183)]],["About 3,900 m².*",[D(7)]],"Within 4%."),
("Length of the pond walls",["413 m.",[B(180)]],["About 412 m for both sides and ends of pond 1 plus a 10 m × 6 m pond 2.*",[D(9),D(8)]],"Matches the small pond 2, not the large one."),
("Stockpile wall",["298 m.",[B(180)]],["About 318 m.*",[D(7)]],"Within 7%."),
("Baffle walls",["5 m³ of concrete.",[B(183)]],["28 walls, about 4 m³.*",[D(11),D(12),D(13)]],"Close. The report text says five walls, so the text should be corrected."),
("Toilet building",["Three doors, three windows, 22 m² of roof.",[B(187)]],["The same.",[D(15),D(16)]],"Matches."),
])]
Q.build(G,sys.argv[2] if len(sys.argv)>2 else 'site4/bq/index.html','Price list (BQ) check','bq','Item',('Price list says','Drawings and report say','What it means'),
 dict(a='Too low',b='Too high',c='Not on drawings',d='Agree'),"CNR's price list against its own drawings",
 "* Measured or worked out for this page, not written by CNR. RM figures use CNR's own rates and are rough. Unit rates are not shown because this page is public. Lengths and areas were measured from CNR's drawings. \"No line found\" means the work is not named in the price list; it may be inside another item. CNR marks nearly all quantities as provisional, to be measured again on site. Page numbers are PDF pages of CNR final report CNR/NCSI/3392/2026/001, dated 09.12.2026. These are questions to clarify, not findings of fault. See also <a href=\"https://azimcimaperlis.github.io/CNR/questions/\">Questions for CNR</a>.",
 "<b>Short answer: they do not fully match.</b> About RM280,000 of work looks missing or too low, and about RM190,000 looks counted too high.* Work with no price at all is not in these figures, so the final cost could be higher than RM2.28 million.")
