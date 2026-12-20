# ENGINE LIBRARY (user ka hukm, 2026-12-20)
QANOON
1. Har horror video se PEHLE yeh poori list parho aur jo file us video mein lag sakti ho lagao.
2. Yahan ki koi file KABHI delete nahi. "Fazool files hatao" mein bhi yeh folder aham hai, mat chhuo.
3. Nayi zaroorat (peeche se haath, nakhun, daurna, girna) = nayi file banao, yahan ek line likho.
4. Kami mile to usi file ko behtar karo, naya juggar shots.py mein mat likho.
5. `python check.py <kirdar>` FAIL ho to render nahi.
6. Chehra/jism khenchna mana. Tukre poore ghoomte hain, jor kapre ke neeche, taangein har frame nayi.

7. LEHAR MANA (user, 2026-12-20): poora jism, sar, background ya screen kabhi lagataar sin() par nahi hilte. Pose ruke, jhat se badle, phir ruke (`thehrao.py`).
8. PUTLI kabhi na kate: aankh `chehra.py` se, purani nazar wali warp (lookwarp) mana.
9. Shock/darr par chehra normal nahi: `jazba.py` jumle se jazba chunta hai, `chehra.jhatka` aankhein bahar nikalta hai.

10. SAKHT CUT MANA (user, 2026-12-20): har scene `jor.py` se narmi se badle; sirf SCARE par sakht cut. Saamne wala banda side par jane se pehle mure (`manzar.murna`). Test clip hamesha EK musalsal hissa ho, alag tukre jor kar nahi.

| File | Kaam |
|---|---|
| core.py | buniyadi auzaar |
| foot.py, walk.py | paon, taang, ghutna |
| steps.py | qadam ka planner: walk, run, sneak, old, limp; khud shuru hona aur rukna |
| act.py | uthao, piyo, ishara, gussa, daro, dastak, kholo, baitho, haanpo; `Kahani` = amal ki tarteeb |
| hands.py | baazu, kaanpna |
| props.py | botal, laltain, phone (nayi cheez = naya function) |
| front.py | saamne aur peeth: chalna, khare rehna (abhi sirf sameer) |
| rengna.py | bhoot ka rengna; shots.py mein `dict(reng=True)` |
| chehra.py | saamne ka chehra: aankhein, jhatka, paseena, neela saya |
| jazba.py | jumle se jazba aur shock ka lafz |
| lipsync.py, mouth.py | huroof se munh ki shakal, saamne aur side |
| eyes.py | palak, side wali aankh |
| thehrao.py | lehar band, ruk ruk kar harkat |
| body.py | golai, motai, daman |
| light.py, visual.py | background se roshni, saya, kinare |
| jor.py | narm scene jor, lambe shot mein narm camera |
| manzar.py | yeh sab shots.py wali video mein khud lagata hai |
| kirdar.py | side wala kirdar (sameer, hina, ustad) |
| prep.py | sheet se naya kirdar kaatna + nuqton ki jaali |
| check.py | `python check.py <naam>`: phisalna, putli, alag tukre, gulabi |
| demo.py, demo2.py, demo3.py | dekhne ki sheets `out/` mein |

## shots.py mein
- `sameer_walk`, `sameer_run`, `sameer_right` khud asli ho jate hain; x = (shuru, aakhir).
- `dict(do="piyo", act=3.)` ya `dict(do=[("walk", 1500), ("khara", .5), ("uthao", 3), ("piyo", 3)])`.
- Purana tareeqa chahiye to `dict(engine=False)`.
- Chhota clip aawaz ke saath: `horror_sheet.yml -f mode=clip -f times="28.9 35"`.
- Naya kirdar: `prep.py` side walk pose -> nuqte `kirdar/<naam>.json` (sameer.json misaal) -> `check.py`.

## BAQI
lehnga/saari wali aurat ki chaal, girna, seedhi charhna, peeche se haath, do logon ka ek doosre ko pakarna, hina/ustad ka saamna aur peeth.
