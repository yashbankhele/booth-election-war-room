# Interview Prep — Booth-Level Election War Room

Kal interview/demo hai toh ye file padh lo. Pehle 2-minute pitch ratto mat, samajh ke apne words me bolo.

## 2-minute pitch (English, interview ke liye)

> "I built a booth-level election analysis for the Ambegaon Assembly constituency in Pune district, using the official Form 20 result sheet from the 2024 Maharashtra election. The seat was decided by only 1,523 votes, so I wanted to see where exactly the election was won and lost.
>
> I extracted all 346 polling stations from the Form 20 PDF with Python and validated the extraction two ways — every booth row adds up arithmetically, and my column totals match the official EVM totals printed in Form 20 exactly.
>
> Then I classified booths by lead percentage into strong, lean and swing segments. The most interesting finding is that the runner-up, Devdatta Nikam, actually won more booths — 173 against the winner's 170 — but Dilip Walse Patil won the seat because his margins in strong booths were larger. 119 booths, covering 36% of all votes, were decided by a lead under 10%.
>
> Finally, I built a priority score combining closeness of contest and booth size, which gives a ranked list of 20 booths where campaign effort matters most, and presented everything in a Streamlit dashboard and a PDF report."

## Agar Hinglish me samjhana pade

"Form 20 official booth-wise result sheet hoti hai. Maine Ambegaon ke 346 booths ka data PDF se nikala, har row validate kiya ki total official total se match kare. Phir booths ko strong, lean aur swing me baanta. Sabse badi finding ye hai ki haarne wale candidate ne zyada booths jeete — 173 vs 170 — lekin jeetne wale ke strong booths ke margin bade the, isliye seat 1,523 votes se nikal gayi. Phir maine priority score banaya — close contest plus bada booth — jisse campaign team ko top 20 booths ki list milti hai jahan sabse zyada mehnat karni chahiye."

## Numbers jo yaad rakhne hain

| Cheez | Number |
|---|---|
| Constituency | 196-Ambegaon, Pune district |
| Total electors | 3,14,885 |
| Turnout | 70.67% |
| Winner | Dilip Walse Patil (NCP) — 1,06,888 votes, 48.29% |
| Runner-up | Devdatta Jayvantrao Nikam (NCP-SP) — 1,05,365 votes, 47.60% |
| Final margin | 1,523 votes (0.69%) |
| Polling stations | 346 (345 me votes recorded, booth 283 zero) |
| Booths won | Dilip 170, Devdatta 173, tied 2 |
| Swing booths | 119 (36% votes) |
| Strong booths | Dilip 73, Devdatta 56 |
| Lean booths | Dilip 46, Devdatta 51 |
| Booths margin < 100 votes | 185 |
| EVM margin / postal effect | 1,661 EVM, postal me −138, final 1,523 |
| Top priority booth | Booth 292 — 1,109 votes, lead sirf −9 |
| 2019 margin | 66,775 votes (35.44%) — seat safe thi |

## Expected questions aur jawab

**Q: Data kahan se liya? Reliable hai?**
Official Form 20 hai, Returning Officer ki signed final result sheet, Pune district administration ki website se. Validation: har booth row ka sum check kiya, aur mere extracted totals Form 20 me printed official EVM totals se exactly match karte hain — 11 candidates, total valid 2,19,585, NOTA 1,146.

**Q: PDF se data kaise nikala?**
PDF me text layer tha, toh pdfplumber/pdftotext se lines parse ki regex se. Har row me serial number, booth number (322A jaise suffix bhi hain) aur 16 numbers hote hain — 11 candidates, total valid, rejected, NOTA, total, tendered. Jo row add up nahi hoti, script error deta hai, silently galat data nahi leta.

**Q: Strong / swing booth ki definition kya hai? Threshold 10% aur 20% kyun?**
Lead % = dono top candidates ke votes ka difference divided by total valid votes. 10% se kam matlab booth kabhi bhi flip ho sakta hai — swing. 20% se zyada matlab base pakka hai — strong. Ye rule-based classification hai, transparent hai. Threshold badalne se counts badalte hain lekin main finding nahi badalti, kyunki 185 booths toh 100 votes se bhi kam margin par the. Dashboard me threshold change karke dikha bhi sakte ho.

**Q: Priority score ka formula? Weights 60/40 kyun?**
60% closeness, 40% booth size. Reason: close booth flip karna easy hai, lekin bada booth flip karne se zyada votes milte hain. Weights judgment call hai, isliye formula code aur report dono me saaf likha hai taaki campaign team apne hisaab se badal sake. ML model isliye nahi lagaya kyunki yahan labeled outcome hi nahi hai — rule-based score zyada honest aur explainable hai.

**Q: Booth-wise turnout % kyun nahi nikala?**
Form 20 me booth-wise electors nahi hote, sirf votes polled hote hain. Bina electors ke turnout % banana matlab number invent karna. Isliye booth size votes polled se measure kiya. Electoral roll summary mil jaye toh real turnout add kar sakte hain — ye planned extension hai.

**Q: 2019 se booth comparison kyun nahi kiya?**
Do reasons. Ek, booth numbers aur polling station locations elections ke beech badal jate hain — bina polling-station list ke match karna false precision hoga. Do, NCP split ke baad party comparison seedha nahi banta: 2019 me runner-up Shiv Sena thi, 2024 me NCP-SP. Isliye 2014–2024 trend sirf constituency level par rakha hai — winner share aur margin, jo comparable hain.

**Q: Booth 283 zero votes — data error hai?**
Form 20 me booth 283 ki poori row zero hai. Maine use delete nahi kiya, "No votes recorded" flag karke classification se bahar rakha. Official document me jo hai wahi report kiya, assume kuch nahi kiya. Ye data quality handling ka example hai.

**Q: Is analysis se campaign team ko kya fayda?**
Teen cheezein. Ek, top 20 priority booths ki ready list — booth workers aur candidate visits wahan pehle. Do, strong booths me persuasion ki jagah turnout operation, kyunki base already convinced hai. Teen, postal ballot segment alag se track karna, kyunki 2024 me postal votes ne margin 138 votes kam kar diya tha.

**Q: Map kyun nahi hai?**
Form 20 me booth location/village nahi hota, sirf number hota hai. Fake pins lagana galat hota. Next step official polling-station list join karke village-level map banana hai. Maine limitation report me saaf likhi hai.

**Q: Yehi kaam dusri constituency par karna ho toh?**
Pipeline ready hai. Sirf Form 20 PDF badalna hai aur candidate column list update karni hai. Extraction, validation, classification, dashboard sab reuse hoga. Pune district ki baaki seats ke Form 20 bhi usi portal par hain.

**Q: SQL kahan use kiya?**
Is project me Pandas use kiya hai kyunki data ek hi table hai. Lekin wahi logic SQL me bhi likh sakta hu — classification CASE WHEN se, priority ranking ROW_NUMBER() se, classification summary GROUP BY se. (Agar pooche toh ye bolna, aur chaaho toh kal subah ek SQL file bhi add kar denge.)

## Resume bullet (copy-paste ready)

> **Booth-Level Election War Room** — Python, Pandas, Streamlit, Plotly
> - Extracted and validated booth-wise results for all 346 polling stations of Ambegaon Assembly constituency from the official Form 20 PDF; extracted totals match official EVM totals exactly.
> - Classified booths into strong/lean/swing segments by lead %; found 119 swing booths covering 36% of votes in a seat decided by 1,523 votes.
> - Built a priority score (closeness + booth size) ranking the top 20 booths for campaign focus; delivered a Streamlit dashboard, Excel workbook and 5-page PDF report.

## Demo ke time kya dikhana hai (order)

1. Dashboard kholo — KPI row aur headline finding (173 vs 170 booths wali baat).
2. Booth classification chart — swing booths sabse zyada hain.
3. Priority Booths tab — booth 292, lead sirf −9, 5 switchers se flip.
4. Booth Explorer — ek classification filter karke dikhao, CSV download.
5. Methodology tab — validation aur limitations. Ye dikhata hai ki tum numbers invent nahi karte.
6. Time mile toh PDF report ke page 1 aur 4.

## Galti jo bilkul nahi karni

- Ye mat bolna ki booth-wise turnout nikala hai — nahi nikala, reason ready hai.
- Village ke naam booth number se guess mat karna.
- 2019 booth comparison ka claim mat karna.
- Agar koi number yaad na aaye toh dashboard/report me dekh ke bolo, guess mat karo.
