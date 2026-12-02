# جمّعلي جهاز على قد ميزانيتي — «هراء»

اكتب ميزانيتك، والتول تدوّر في محلات الكمبيوتر في مصر وتجيبلك أحسن تجميعة متوفرة دلوقتي من كل نوع:
Intel أو AMD مع NVIDIA أو AMD، وكل قطعة متوافقة ومتوفرة في نفس المحل، ومعاها لينك صفحتها.

- المحلات: سيجما، النخيلي، كمبيومارتس، الفرنسية، البدر
- الأسعار بتتحدّث كل يوم بعد نص الليل
- اختيار شاشة 120 / 165 / 240 هيرتز، وسعرها بيتخصم من الميزانية
- الكولر بيتضاف لوحده لو البروسيسور Tray أو المروحة بتاعته ضعيفة
- مفيش بروسيسورات ضعيفة (i3 / Ryzen 3) عشان ميبقاش فيه عنق زجاجة

الأسعار والتوفر من مواقع المحلات وقت آخر تحديث، والسعر النهائي بيتأكد من المحل نفسه.

فكرة وتنفيذ [@AliGamingRig](https://www.youtube.com/@AliGamingRig) ·
[Instagram](https://www.instagram.com/ali_ibrahim_11_11) ·
[TikTok](https://www.tiktok.com/@aliibrahim_11_11)

## How it works
- `scrape.py` reads in-stock parts from each store (Shopify JSON, WooCommerce Store API, OpenCart pages, Sigma's search page)
- `parts.py` + `catalog.py` work out what each part is (socket, memory type, size, watts, cooler...) and write `docs/data.js`
- `docs/` is the whole site: `index.html` + `builder.js` build the compatible options in the browser
- `auto_update.py` runs every night on the owner's PC, then pushes the new `docs/data.js`; GitHub Pages republishes it
- Details and upkeep: [NOTES.md](NOTES.md)
