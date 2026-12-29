# The first log of F1 to F75

This is the long log as it was first written. **The current list of all findings is [BUGS.md](../../BUGS.md)**, and the clips are on the [Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/) page. The links to `evidence.json` and `out/` below point to folders on our own computers. The same requests and replies are in [`voice-bugs/data`](../../voice-bugs/data).

## F1. A vowel sign or virama is treated as the end of a word

**Severity: Critical.** A dictionary entry rewrites the inside of a longer Indian-script word, and an entry ending in a vowel sign or virama is never applied. Seen in hi, mr, bn, ta, te, kn, gu, pa.

Source runs: `skill-1798430109930-1` (2026-12-28-092509-api-live). Every request and reply: [F1/evidence.json](F1/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | hi-IN | आज रामायण का पाठ है। | राम → आम | आज अमायण का पाठ है। | [api-1.wav](../../out/findings/F1/clips/api-1.wav) |
| N-1 | hi-IN | आज रामायण का पाठ है। | none | आज रामायण का पाठ है। | [api-2.wav](../../out/findings/F1/clips/api-2.wav) |
| N-2 | hi-IN | आज राम घर आया। | राम → आम, पानी → दूध | आज आम घर आया। | [api-5.wav](../../out/findings/F1/clips/api-5.wav) |
| N-2 | hi-IN | मुझे पानी चाहिए। | राम → आम, पानी → दूध | मुझे पानी चाहिए | [api-6.wav](../../out/findings/F1/clips/api-6.wav) |
| N-3 | mr-IN | आज रामायण वाचन आहे. | राम → आंबा | आज आंबायण वाचन आहे | [api-9.wav](../../out/findings/F1/clips/api-9.wav) |
| N-3 | mr-IN | आज रामायण वाचन आहे. | none | आज रामायण वाचन आहे | [api-10.wav](../../out/findings/F1/clips/api-10.wav) |
| N-4 | mr-IN | आज राम घरी आला. | राम → आंबा, पाणी → दूध | आज आंबा घरी आला | [api-13.wav](../../out/findings/F1/clips/api-13.wav) |
| N-4 | mr-IN | मला पाणी हवे आहे. | राम → आंबा, पाणी → दूध | मला पाणी हवे आहे | [api-14.wav](../../out/findings/F1/clips/api-14.wav) |
| N-5 | bn-IN | আপনার মনোনয়ন গ্রহণ করা হয়েছে। | মন → আম | আপনার আমানয়ন গ্রহণ করা হয়েছে। | [api-17.wav](../../out/findings/F1/clips/api-17.wav) |
| N-5 | bn-IN | আপনার মনোনয়ন গ্রহণ করা হয়েছে। | none | আপনার মনোনয়ন গ্রহণ করা হয়েছে। | [api-18.wav](../../out/findings/F1/clips/api-18.wav) |
| N-6 | bn-IN | আমার মন ভালো আছে। | মন → আম, পানি → দুধ | আমার আম ভালো আছে | [api-21.wav](../../out/findings/F1/clips/api-21.wav) |
| N-6 | bn-IN | আমার পানি চাই। | মন → আম, পানি → দুধ | আমার পানি চাই | [api-22.wav](../../out/findings/F1/clips/api-22.wav) |
| N-7 | ta-IN | மரம்வெட்டி இன்று வருவார். | மரம் → வீடு | வீடு வெட்டி இன்று வருவார் | [api-25.wav](../../out/findings/F1/clips/api-25.wav) |
| N-7 | ta-IN | மரம்வெட்டி இன்று வருவார். | none | மரம்பெட்டி இன்று வருவார். | [api-26.wav](../../out/findings/F1/clips/api-26.wav) |
| N-8 | ta-IN | அந்த மரம் பெரியது. | மரம் → வீடு, பால் → தேன் | அந்த மரம் பெரியது | [api-29.wav](../../out/findings/F1/clips/api-29.wav) |
| N-8 | ta-IN | எனக்கு பால் வேண்டும். | மரம் → வீடு, பால் → தேன் | எனக்கு பால் வேண்டும் | [api-30.wav](../../out/findings/F1/clips/api-30.wav) |
| N-9 | te-IN | ఈ రోజు రామాయణం పారాయణం ఉంది. | రామ → మామిడి | ఈరోజు మామిడాయనం పారాయణం ఉంది | [api-33.wav](../../out/findings/F1/clips/api-33.wav) |
| N-9 | te-IN | ఈ రోజు రామాయణం పారాయణం ఉంది. | none | ఈరోజు రామాయణం పారాయణం ఉంది | [api-34.wav](../../out/findings/F1/clips/api-34.wav) |
| N-10 | te-IN | ఈ రోజు రామ ఇంటికి వచ్చాడు. | రామ → మామిడి, పాలు → తేనె | ఈరోజు మామిడి ఇంటికి వచ్చాడు | [api-37.wav](../../out/findings/F1/clips/api-37.wav) |
| N-10 | te-IN | నాకు పాలు కావాలి. | రామ → మామిడి, పాలు → తేనె | నాకు పాలు కావాలి | [api-38.wav](../../out/findings/F1/clips/api-38.wav) |
| N-11 | kn-IN | ಇಂದು ರಾಮಾಯಣ ಪಠಣ ಇದೆ. | ರಾಮ → ಮಾವು | ಇಂದು ಮಾವಾಯಣ ಪಟ್ಟಣ ಇದೆ. | [api-41.wav](../../out/findings/F1/clips/api-41.wav) |
| N-11 | kn-IN | ಇಂದು ರಾಮಾಯಣ ಪಠಣ ಇದೆ. | none | ಇಂದು ರಾಮಾಯಣ ಪಠಣ ಇದೆ. | [api-42.wav](../../out/findings/F1/clips/api-42.wav) |
| N-12 | kn-IN | ಇಂದು ರಾಮ ಮನೆಗೆ ಬಂದ. | ರಾಮ → ಮಾವು, ಹಾಲು → ಜೇನು | ಇಂದು ಮಾವು ಮನೆಗೆ ಬಂದ | [api-45.wav](../../out/findings/F1/clips/api-45.wav) |
| N-12 | kn-IN | ನನಗೆ ಹಾಲು ಬೇಕು. | ರಾಮ → ಮಾವು, ಹಾಲು → ಜೇನು | ನನಗೆ ಹಾಲು ಬೇಕು | [api-46.wav](../../out/findings/F1/clips/api-46.wav) |
| N-15 | gu-IN | આજે રામાયણનો પાઠ છે. | રામ → કેરી | આજે કેરી આયણનો પાઠ છે | [api-53.wav](../../out/findings/F1/clips/api-53.wav) |
| N-15 | gu-IN | આજે રામાયણનો પાઠ છે. | none | આજે રામાયણનો પાઠ છે | [api-54.wav](../../out/findings/F1/clips/api-54.wav) |
| N-16 | gu-IN | આજે રામ ઘરે આવ્યો. | રામ → કેરી, પાણી → દૂધ | આજે એ કેરી ઘરે આવ્યો | [api-57.wav](../../out/findings/F1/clips/api-57.wav) |
| N-16 | gu-IN | મને પાણી જોઈએ છે. | રામ → કેરી, પાણી → દૂધ | મને પાણી જોઈએ છે | [api-58.wav](../../out/findings/F1/clips/api-58.wav) |
| N-17 | pa-IN | ਅੱਜ ਰਾਮਾਇਣ ਦਾ ਪਾਠ ਹੈ। | ਰਾਮ → ਅੰਬ | ਅੱਜ ਅੰਬਾਇਣ ਦਾ ਪਾਠ ਹੈ | [api-61.wav](../../out/findings/F1/clips/api-61.wav) |
| N-17 | pa-IN | ਅੱਜ ਰਾਮਾਇਣ ਦਾ ਪਾਠ ਹੈ। | none | ਅੱਜ ਰਾਮਾਇਣ ਦਾ ਪਾਠ ਹੈ | [api-62.wav](../../out/findings/F1/clips/api-62.wav) |
| N-18 | pa-IN | ਅੱਜ ਰਾਮ ਘਰ ਆਇਆ। | ਰਾਮ → ਅੰਬ, ਪਾਣੀ → ਦੁੱਧ | ਅੱਜ ਅੰਬ ਘਰ ਆਇਆ। | [api-65.wav](../../out/findings/F1/clips/api-65.wav) |
| N-18 | pa-IN | ਮੈਨੂੰ ਪਾਣੀ ਚਾਹੀਦਾ ਹੈ। | ਰਾਮ → ਅੰਬ, ਪਾਣੀ → ਦੁੱਧ | ਮੈਨੂੰ ਪਾਣੀ ਚਾਹੀਦਾ ਹੈ | [api-66.wav](../../out/findings/F1/clips/api-66.wav) |
| N-52 | hi-IN | सुबह की सैर | सु → रात | रात बह की सैर | [api-150.wav](../../out/findings/F1/clips/api-150.wav) |
| N-52 | hi-IN | सुबह की सैर | none | सुबह की सैर। | [api-151.wav](../../out/findings/F1/clips/api-151.wav) |
| N-89 | hi-IN | नमस्ते दोस्त और नमस्तेदोस्त | नमस्ते → hello | नमस्ते दोस्त और हेलो दोस्त | [api-218.wav](../../out/findings/F1/clips/api-218.wav) |
| N-89 | hi-IN | नमस्ते दोस्त और नमस्तेदोस्त | none | नमस्ते दोस्त और नमस्ते दोस्त। | [api-219.wav](../../out/findings/F1/clips/api-219.wav) |

## F2. An entry misses the same word typed with other code points

**Severity: High.** Matching is by exact code points (no Unicode normalisation). Seen in en, hi, bn, ta, te, kn, ml, mr, pa, od, and in gu with a zero-width non-joiner.

Source runs: `skill-1798436503056-1` (2026-12-28-111143-api-live). Every request and reply: [F2/evidence.json](F2/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | Your code is Béta 5 | Béta → Mango | Your code is mango five | [api-1.wav](../../out/findings/F2/clips/api-1.wav) |
| N-1 | en-IN | Your code is Béta 5 | Béta → Mango | Your code is beta five | [api-2.wav](../../out/findings/F2/clips/api-2.wav) |
| N-1 | en-IN | Your code is Béta 5 | Béta → Mango | Your code is beta five | [api-3.wav](../../out/findings/F2/clips/api-3.wav) |
| N-1 | en-IN | Your code is Béta 5 | none | Your code is B T A five | [api-4.wav](../../out/findings/F2/clips/api-4.wav) |
| N-3 | hi-IN | आपका कोड है ज़हर 5 | ज़हर → आम | आपका कोड है आम पाँच। | [api-7.wav](../../out/findings/F2/clips/api-7.wav) |
| N-3 | hi-IN | आपका कोड है ज़हर 5 | ज़हर → आम | आपका कोड है ज़हर पाँच। | [api-8.wav](../../out/findings/F2/clips/api-8.wav) |
| N-3 | hi-IN | आपका कोड है ज़हर 5 | ज़हर → आम | आपका कोड है ज़हर पाँच। | [api-9.wav](../../out/findings/F2/clips/api-9.wav) |
| N-3 | hi-IN | आपका कोड है ज़हर 5 | none | आपका कोड है ज़हर पाँच। | [api-10.wav](../../out/findings/F2/clips/api-10.wav) |
| N-5 | bn-IN | আপনার কোড হল নিয়ম 5 | নিয়ম → আম | আপনার কোড হল আম পাঁচ। | [api-13.wav](../../out/findings/F2/clips/api-13.wav) |
| N-5 | bn-IN | আপনার কোড হল নিয়ম 5 | নিয়ম → আম | আপনার কোড হল নিয়ম পাঁচ | [api-14.wav](../../out/findings/F2/clips/api-14.wav) |
| N-5 | bn-IN | আপনার কোড হল নিয়ম 5 | নিয়ম → আম | আপনার কোড হল নিয়ম পাঁচ | [api-15.wav](../../out/findings/F2/clips/api-15.wav) |
| N-5 | bn-IN | আপনার কোড হল নিয়ম 5 | none | আপনার কোড হল নিয়ম পাঁচ | [api-16.wav](../../out/findings/F2/clips/api-16.wav) |
| N-7 | ta-IN | உங்கள் குறியீடு சொந்த 5 | சொந்த → வீடு | உங்கள் குறியீடு வீடு ஐந்து | [api-19.wav](../../out/findings/F2/clips/api-19.wav) |
| N-7 | ta-IN | உங்கள் குறியீடு சொந்த 5 | சொந்த → வீடு | உங்கள் குறியீடு சார்ந்த ஐந்து | [api-20.wav](../../out/findings/F2/clips/api-20.wav) |
| N-7 | ta-IN | உங்கள் குறியீடு சொந்த 5 | சொந்த → வீடு | உங்கள் குறியீடு சொந்த ஐந்து | [api-21.wav](../../out/findings/F2/clips/api-21.wav) |
| N-7 | ta-IN | உங்கள் குறியீடு சொந்த 5 | none | உங்கள் குறியீடு சொந்த ஐந்து | [api-22.wav](../../out/findings/F2/clips/api-22.wav) |
| N-9 | te-IN | మీ కోడ్ సైనిక 5 | సైనిక → మామిడి | మీ కోడ్ మామిడి ఐదు | [api-25.wav](../../out/findings/F2/clips/api-25.wav) |
| N-9 | te-IN | మీ కోడ్ సైనిక 5 | సైనిక → మామిడి | మీ కోడ్ సైనిక ఐదు | [api-26.wav](../../out/findings/F2/clips/api-26.wav) |
| N-9 | te-IN | మీ కోడ్ సైనిక 5 | సైనిక → మామిడి | మీ కోడ్ సైనిక ఐదు | [api-27.wav](../../out/findings/F2/clips/api-27.wav) |
| N-9 | te-IN | మీ కోడ్ సైనిక 5 | none | మీ కోడ్ సైనిక ఐదు | [api-28.wav](../../out/findings/F2/clips/api-28.wav) |
| N-11 | gu-IN | તમારો કોડ છે અકબર 5 | અકબર → કેરી | તમારો કોડ છે કેરી પાંચ | [api-31.wav](../../out/findings/F2/clips/api-31.wav) |
| N-11 | gu-IN | તમારો કોડ છે અક‌બર 5 | અકબર → કેરી | તમારો કોડ છે અકબર પાંચ | [api-32.wav](../../out/findings/F2/clips/api-32.wav) |
| N-11 | gu-IN | તમારો કોડ છે અકબર 5 | અક‌બર → કેરી | તમારો કોડ છે અકબર પાંચ | [api-33.wav](../../out/findings/F2/clips/api-33.wav) |
| N-11 | gu-IN | તમારો કોડ છે અક‌બર 5 | none | તમારો કોડ છે અકબર પાંચ | [api-34.wav](../../out/findings/F2/clips/api-34.wav) |
| N-13 | kn-IN | ನಿಮ್ಮ ಕೋಡ್ ನೀರವ 5 | ನೀರವ → ಮಾವು | ನಿಮ್ಮ ಕೋಡ್ ಮಾವು ಐದು | [api-37.wav](../../out/findings/F2/clips/api-37.wav) |
| N-13 | kn-IN | ನಿಮ್ಮ ಕೋಡ್ ನೀರವ 5 | ನೀರವ → ಮಾವು | ನಿಮ್ಮ ಕೋಡ್ ನೀರವ ಐದು | [api-38.wav](../../out/findings/F2/clips/api-38.wav) |
| N-13 | kn-IN | ನಿಮ್ಮ ಕೋಡ್ ನೀರವ 5 | ನೀರವ → ಮಾವು | ನಿಮ್ಮ ಕೋಡ್ ನೀರವ ಐದು | [api-39.wav](../../out/findings/F2/clips/api-39.wav) |
| N-13 | kn-IN | ನಿಮ್ಮ ಕೋಡ್ ನೀರವ 5 | none | ನಿಮ್ಮ ಕೋಡ್ ನೀರವ ಐದು | [api-40.wav](../../out/findings/F2/clips/api-40.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ കോഡ് പൊന്നപ്പ 5 | പൊന്നപ്പ → മാങ്ങ | നിങ്ങളുടെ കോഡ് മാങ്ങ അഞ്ച് | [api-43.wav](../../out/findings/F2/clips/api-43.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ കോഡ് പൊന്നപ്പ 5 | പൊന്നപ്പ → മാങ്ങ | നിങ്ങളുടെ കോഡ് പന്നപ്പ അഞ്ച് | [api-44.wav](../../out/findings/F2/clips/api-44.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ കോഡ് പൊന്നപ്പ 5 | പൊന്നപ്പ → മാങ്ങ | നിങ്ങളുടെ കോഡ് പൊന്നപ്പ അഞ്ച് | [api-45.wav](../../out/findings/F2/clips/api-45.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ കോഡ് പൊന്നപ്പ 5 | none | നിങ്ങളുടെ കോഡ് പൊന്നപ്പ അഞ്ച് | [api-46.wav](../../out/findings/F2/clips/api-46.wav) |
| N-17 | mr-IN | तुमचा कोड आहे फ़रक 5 | फ़रक → आंबा | तुमचा कोड आहे आंबा पाच | [api-49.wav](../../out/findings/F2/clips/api-49.wav) |
| N-17 | mr-IN | तुमचा कोड आहे फ़रक 5 | फ़रक → आंबा | तुमचा कोड आहे फरक पाच | [api-50.wav](../../out/findings/F2/clips/api-50.wav) |
| N-17 | mr-IN | तुमचा कोड आहे फ़रक 5 | फ़रक → आंबा | तुमचा कोड आहे फरक पाच | [api-51.wav](../../out/findings/F2/clips/api-51.wav) |
| N-17 | mr-IN | तुमचा कोड आहे फ़रक 5 | none | तुमचा कोड आहे फरक पाच | [api-52.wav](../../out/findings/F2/clips/api-52.wav) |
| N-19 | pa-IN | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਸ਼ਹਿਰ 5 | ਸ਼ਹਿਰ → ਅੰਬ | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਅੰਬ ਪੰਜ। | [api-55.wav](../../out/findings/F2/clips/api-55.wav) |
| N-19 | pa-IN | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਸ਼ਹਿਰ 5 | ਸ਼ਹਿਰ → ਅੰਬ | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਸ਼ਹਿਰ ਪੰਜ। | [api-56.wav](../../out/findings/F2/clips/api-56.wav) |
| N-19 | pa-IN | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਸ਼ਹਿਰ 5 | ਸ਼ਹਿਰ → ਅੰਬ | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਸ਼ਹਿਰ ਪੰਜ | [api-57.wav](../../out/findings/F2/clips/api-57.wav) |
| N-19 | pa-IN | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਸ਼ਹਿਰ 5 | none | ਤੁਹਾਡਾ ਕੋਡ ਹੈ ਸ਼ਹਿਰ ਪੰਜ। | [api-58.wav](../../out/findings/F2/clips/api-58.wav) |
| N-21 | od-IN | ଆପଣଙ୍କ କୋଡ୍ ବଡ଼ମନ 5 | ବଡ଼ମନ → ଆମ୍ବ | ଆପଣଙ୍କ କୋଡ଼୍ ଆମ୍ବ ପାଞ୍ଚ | [api-61.wav](../../out/findings/F2/clips/api-61.wav) |
| N-21 | od-IN | ଆପଣଙ୍କ କୋଡ୍ ବଡ଼ମନ 5 | ବଡ଼ମନ → ଆମ୍ବ | ଆପଣଙ୍କ କୋଡ୍ ବଡ଼ମନ୍ ପାଞ୍ଚ। | [api-62.wav](../../out/findings/F2/clips/api-62.wav) |
| N-21 | od-IN | ଆପଣଙ୍କ କୋଡ୍ ବଡ଼ମନ 5 | ବଡ଼ମନ → ଆମ୍ବ | ଆପଣଙ୍କ କୋଡ଼୍ ବଡ଼ ମନ ପାଞ୍ଚ। | [api-63.wav](../../out/findings/F2/clips/api-63.wav) |
| N-21 | od-IN | ଆପଣଙ୍କ କୋଡ୍ ବଡ଼ମନ 5 | none | ଆପଣଙ୍କ କୋଡ଼୍ ବଡ଼ମାନ ପାଞ୍ଚ | [api-64.wav](../../out/findings/F2/clips/api-64.wav) |

## F3. Dictionary matching ignores case

**Severity: High.** Entries US and IT also replace the ordinary words us and it.

Source runs: `skill-1798430109930-1` (2026-12-28-092509-api-live). Every request and reply: [F3/evidence.json](F3/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-25 | en-IN | Please call us if it is late. | US → United States, IT → information technology | Please call United States if information technology is late. | [api-93.wav](../../out/findings/F3/clips/api-93.wav) |
| N-25 | en-IN | Please call us if it is late. | none | Please call us if it is late. | [api-94.wav](../../out/findings/F3/clips/api-94.wav) |

## F4. MG Road is read as milligram Road

**Severity: Medium.** No dictionary involved. A common Indian address is changed.

Source runs: `skill-1798436503056-1` (2026-12-28-111143-api-live). Every request and reply: [F4/evidence.json](F4/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-56 | en-IN | Visit shop.example.in or write 42 MG Road Bengaluru | none | Visit shop dot example dot in or write forty two milligram Road Bengaluru | [api-110.wav](../../out/findings/F4/clips/api-110.wav) |
| N-56 | en-IN | Visit shop.example.in or write 42 MG Road Bengaluru | none | Visit shop dot example dot in or write forty two milligram road Bengaluru | [api-111.wav](../../out/findings/F4/clips/api-111.wav) |

## F5. A hyphen counts as a word break (may be intended)

**Severity: Medium.** Entries no and non replace one half of no-show and non-refundable.

Source runs: `skill-1798430109930-1` (2026-12-28-092509-api-live). Every request and reply: [F5/evidence.json](F5/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-22 | en-IN | This ticket is non-refundable. | no → number, non → noon | This ticket is noon refundable. | [api-77.wav](../../out/findings/F5/clips/api-77.wav) |
| N-22 | en-IN | This ticket is non-refundable. | none | This ticket is non-refundable. | [api-78.wav](../../out/findings/F5/clips/api-78.wav) |
| N-22 | en-IN | A no-show fee applies. | no → number, non → noon | A number show fee applies. | [api-79.wav](../../out/findings/F5/clips/api-79.wav) |
| N-22 | en-IN | A no-show fee applies. | none | A no-show fee applies. | [api-80.wav](../../out/findings/F5/clips/api-80.wav) |

## F6. A line break between list items adds a long silence

**Severity: Medium.** Twelve items take 20 to 37 s with line breaks against 6 to 12 s with commas or spaces: 13 to 18 s of it is silence. Measured in the audio, all 11 languages. The guide says a line break is a longer pause; the size is the problem.

Source runs: `skill-1798448839473-1` (2026-12-28-143719-api-live), `skill-1798449308487-1` (2026-12-28-144508-api-live), `skill-1798450383739-1` (2026-12-28-150303-api-live). Every request and reply: [F6/evidence.json](F6/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-9 | hi-IN | आम, केला, चावल, दूध, चीनी, नमक, चाय, तेल, आटा, प्याज़, आलू, पानी. | none | आम केला चावल दूध चीनी नमक चाय तेल आटा प्याज़ आलू पानी | [143719-api-7.wav](../../out/findings/F6/clips/143719-api-7.wav) |
| N-9 | hi-IN | आम केला चावल दूध चीनी नमक चाय तेल आटा प्याज़ आलू पानी | none | आम केला चावल दूध चीनी नमक चाय तेल आटा प्याज़ आलू पानी | [143719-api-8.wav](../../out/findings/F6/clips/143719-api-8.wav) |
| N-9 | hi-IN | आम केला चावल दूध चीनी नमक चाय तेल आटा प्याज़ आलू पानी | none | आम केला चावल दूध चीनी नमक चाय तेल आटा प्याज़ आलू पानी | [143719-api-9.wav](../../out/findings/F6/clips/143719-api-9.wav) |
| N-42 | en-IN | Mango, banana, rice, milk, sugar, salt, tea, oil, flour, onion, potato, water. | none | Mango banana rice milk sugar salt tea oil flour onion potato water | [144508-api-186.wav](../../out/findings/F6/clips/144508-api-186.wav) |
| N-42 | en-IN | Mango banana rice milk sugar salt tea oil flour onion potato water | none | Mango banana rice milk sugar salt tea oil flour onion potato water | [144508-api-187.wav](../../out/findings/F6/clips/144508-api-187.wav) |
| N-42 | en-IN | Mango banana rice milk sugar salt tea oil flour onion potato water | none | Mango, banana, rice, milk, sugar, salt, tea, oil, flour, onion, potato, water. | [144508-api-188.wav](../../out/findings/F6/clips/144508-api-188.wav) |
| N-43 | bn-IN | আম, কলা, চাল, দুধ, চিনি, নুন, চা, তেল, আটা, পেঁয়াজ, আলু, জল. | none | আম কলা চাল দুধ চিনি নুন চা তেল আটা পেঁয়াজ আলু জল | [144508-api-189.wav](../../out/findings/F6/clips/144508-api-189.wav) |
| N-43 | bn-IN | আম কলা চাল দুধ চিনি নুন চা তেল আটা পেঁয়াজ আলু জল | none | আম কলা চাল দুধ চিনি নুন চা তেল আটা পেঁয়াজ আলু জল | [144508-api-190.wav](../../out/findings/F6/clips/144508-api-190.wav) |
| N-43 | bn-IN | আম কলা চাল দুধ চিনি নুন চা তেল আটা পেঁয়াজ আলু জল | none | আম কলা চাল দুধ ঘি চিনি নুন চা বা তেল আটা পেঁয়াজ আলু জল | [144508-api-191.wav](../../out/findings/F6/clips/144508-api-191.wav) |
| N-44 | ta-IN | மாம்பழம், வாழைப்பழம், அரிசி, பால், சர்க்கரை, உப்பு, தேநீர், எண்ணெய், மாவு, வெங்காயம், உருளைக்கிழங்கு, தண்ணீர். | none | மாம்பழம் வாழைப்பழம் அரிசி பால் சர்க்கரை உப்பு தேநீர் எண்ணெய் மாவு வெங்காயம் உருளைக்கிழங்கு தண்ணீர் | [144508-api-192.wav](../../out/findings/F6/clips/144508-api-192.wav) |
| N-44 | ta-IN | மாம்பழம் வாழைப்பழம் அரிசி பால் சர்க்கரை உப்பு தேநீர் எண்ணெய் மாவு வெங்காயம் உருளைக்கிழங்கு தண்ணீர் | none | மாம்பழம் வாழைப்பழம் அரிசி பால் சர்க்கரை உப்பு தேநீர் எண்ணெய் மாவு வெங்காயம் உருளைக்கிழங்கு தண்ணீர் | [144508-api-193.wav](../../out/findings/F6/clips/144508-api-193.wav) |
| N-44 | ta-IN | மாம்பழம் வாழைப்பழம் அரிசி பால் சர்க்கரை உப்பு தேநீர் எண்ணெய் மாவு வெங்காயம் உருளைக்கிழங்கு தண்ணீர் | none | மாம்பழம் வாழைப்பழம் அரிசி பால் சர்க்கரை உப்பு தேநீர் எண்ணெய் மாவு வெங்காயம் உருளைக்கிழங்கு தண்ணீர் | [144508-api-194.wav](../../out/findings/F6/clips/144508-api-194.wav) |
| N-45 | te-IN | మామిడి, అరటి, బియ్యం, పాలు, చక్కెర, ఉప్పు, టీ, నూనె, పిండి, ఉల్లిపాయ, బంగాళాదుంప, నీరు. | none | మామిడి అరటి బియ్యం పాలు చక్కెర ఉప్పు టీ నూనె పిండి ఉల్లిపాయ బంగాళాదుంప నీరు | [144508-api-195.wav](../../out/findings/F6/clips/144508-api-195.wav) |
| N-45 | te-IN | మామిడి అరటి బియ్యం పాలు చక్కెర ఉప్పు టీ నూనె పిండి ఉల్లిపాయ బంగాళాదుంప నీరు | none | మామిడి అరటి బియ్యం పాలు చక్కెర ఉప్పు టీ నూనె పిండి ఉల్లిపాయ బంగాళాదుంప నీరు | [144508-api-196.wav](../../out/findings/F6/clips/144508-api-196.wav) |
| N-45 | te-IN | మామిడి అరటి బియ్యం పాలు చక్కెర ఉప్పు టీ నూనె పిండి ఉల్లిపాయ బంగాళాదుంప నీరు | none | None | [144508-api-197.wav](../../out/findings/F6/clips/144508-api-197.wav) |
| N-46 | gu-IN | કેરી, કેળું, ચોખા, દૂધ, ખાંડ, મીઠું, ચા, તેલ, લોટ, ડુંગળી, બટાકા, પાણી. | none | કેરી કેળું ચોખા દૂધ ખાંડ મીઠું ચા તેલ લોટ ડુંગળી બટાકા પાણી | [144508-api-198.wav](../../out/findings/F6/clips/144508-api-198.wav) |
| N-46 | gu-IN | કેરી કેળું ચોખા દૂધ ખાંડ મીઠું ચા તેલ લોટ ડુંગળી બટાકા પાણી | none | કેરી કેળું ચોખા દૂધ ખાંડ મીઠું ચા તેલ લોટ ડુંગળી બટાકા પાણી | [144508-api-199.wav](../../out/findings/F6/clips/144508-api-199.wav) |
| N-46 | gu-IN | કેરી કેળું ચોખા દૂધ ખાંડ મીઠું ચા તેલ લોટ ડુંગળી બટાકા પાણી | none | None | [144508-api-200.wav](../../out/findings/F6/clips/144508-api-200.wav) |
| N-1 | kn-IN | ಮಾವು, ಬಾಳೆಹಣ್ಣು, ಅಕ್ಕಿ, ಹಾಲು, ಸಕ್ಕರೆ, ಉಪ್ಪು, ಚಹಾ, ಎಣ್ಣೆ, ಹಿಟ್ಟು, ಈರುಳ್ಳಿ, ಆಲೂಗಡ್ಡೆ, ನೀರು. | none | ಮಾವು ಬಾಳೆಹಣ್ಣು ಅಕ್ಕಿ ಹಾಲು ಸಕ್ಕರೆ ಉಪ್ಪು ಚಹಾ ಎಣ್ಣೆ ಹಿಟ್ಟು ಈರುಳ್ಳಿ ಆಲೂಗಡ್ಡೆ ನೀರು | [150303-api-1.wav](../../out/findings/F6/clips/150303-api-1.wav) |
| N-1 | kn-IN | ಮಾವು ಬಾಳೆಹಣ್ಣು ಅಕ್ಕಿ ಹಾಲು ಸಕ್ಕರೆ ಉಪ್ಪು ಚಹಾ ಎಣ್ಣೆ ಹಿಟ್ಟು ಈರುಳ್ಳಿ ಆಲೂಗಡ್ಡೆ ನೀರು | none | ಮಾವು ಬಾಳೆಹಣ್ಣು ಅಕ್ಕಿ ಹಾಲು ಸಕ್ಕರೆ ಉಪ್ಪು ಚಹಾ ಎಣ್ಣೆ ಹಿಟ್ಟು ಈರುಳ್ಳಿ ಆಲೂಗಡ್ಡೆ ನೀರು | [150303-api-2.wav](../../out/findings/F6/clips/150303-api-2.wav) |
| N-1 | kn-IN | ಮಾವು ಬಾಳೆಹಣ್ಣು ಅಕ್ಕಿ ಹಾಲು ಸಕ್ಕರೆ ಉಪ್ಪು ಚಹಾ ಎಣ್ಣೆ ಹಿಟ್ಟು ಈರುಳ್ಳಿ ಆಲೂಗಡ್ಡೆ ನೀರು | none | ಮಾವು ಬಾಳೆಹಣ್ಣು ಅಕ್ಕಿ ಹಾಲು ಸಕ್ಕರೆ ಉಪ್ಪು ಚಹಾ ಎಣ್ಣೆ ಹಿಟ್ಟು ಈರುಳ್ಳಿ ಆಲೂಗಡ್ಡೆ ನೀರು | [150303-api-3.wav](../../out/findings/F6/clips/150303-api-3.wav) |
| N-2 | ml-IN | മാങ്ങ, വാഴപ്പഴം, അരി, പാൽ, പഞ്ചസാര, ഉപ്പ്, ചായ, എണ്ണ, മാവ്, ഉള്ളി, ഉരുളക്കിഴങ്ങ്, വെള്ളം. | none | മാങ്ങ വാഴപ്പഴം അരി പാൽ പഞ്ചസാര ഉപ്പ് ചായ എണ്ണ മാവ് ഉള്ളി ഉരുളക്കിഴങ്ങ് വെള്ളം | [150303-api-4.wav](../../out/findings/F6/clips/150303-api-4.wav) |
| N-2 | ml-IN | മാങ്ങ വാഴപ്പഴം അരി പാൽ പഞ്ചസാര ഉപ്പ് ചായ എണ്ണ മാവ് ഉള്ളി ഉരുളക്കിഴങ്ങ് വെള്ളം | none | മാങ്ങ വാഴപ്പഴം അരി പാൽ പഞ്ചസാര ഉപ്പ് ചായ എണ്ണ മാവ് ഉള്ളി ഉരുളക്കിഴങ്ങ് വെള്ളം | [150303-api-5.wav](../../out/findings/F6/clips/150303-api-5.wav) |
| N-2 | ml-IN | മാങ്ങ വാഴപ്പഴം അരി പാൽ പഞ്ചസാര ഉപ്പ് ചായ എണ്ണ മാവ് ഉള്ളി ഉരുളക്കിഴങ്ങ് വെള്ളം | none | None | [150303-api-6.wav](../../out/findings/F6/clips/150303-api-6.wav) |
| N-3 | mr-IN | आंबा, केळे, तांदूळ, दूध, साखर, मीठ, चहा, तेल, पीठ, कांदा, बटाटा, पाणी. | none | आंबा केळे तांदूळ दूध साखर मीठ चहा तेल पीठ कांदा बटाटा पाणी | [150303-api-7.wav](../../out/findings/F6/clips/150303-api-7.wav) |
| N-3 | mr-IN | आंबा केळे तांदूळ दूध साखर मीठ चहा तेल पीठ कांदा बटाटा पाणी | none | आंबा केळे तांदूळ दूध साखर मीठ चहा तेल पीठ कांदा बटाटा पाणी | [150303-api-8.wav](../../out/findings/F6/clips/150303-api-8.wav) |
| N-3 | mr-IN | आंबा केळे तांदूळ दूध साखर मीठ चहा तेल पीठ कांदा बटाटा पाणी | none | None | [150303-api-9.wav](../../out/findings/F6/clips/150303-api-9.wav) |
| N-4 | pa-IN | ਅੰਬ, ਕੇਲਾ, ਚੌਲ, ਦੁੱਧ, ਖੰਡ, ਲੂਣ, ਚਾਹ, ਤੇਲ, ਆਟਾ, ਪਿਆਜ਼, ਆਲੂ, ਪਾਣੀ. | none | ਅੰਬ ਕੇਲਾ ਚੌਲ ਦੁੱਧ ਖੰਡ ਲੂਣ ਚਾਹ ਤੇਲ ਆਟਾ ਪਿਆਜ਼ ਆਲੂ ਪਾਣੀ | [150303-api-10.wav](../../out/findings/F6/clips/150303-api-10.wav) |
| N-4 | pa-IN | ਅੰਬ ਕੇਲਾ ਚੌਲ ਦੁੱਧ ਖੰਡ ਲੂਣ ਚਾਹ ਤੇਲ ਆਟਾ ਪਿਆਜ਼ ਆਲੂ ਪਾਣੀ | none | ਅੰਬ ਕੇਲਾ ਚੌਲ ਦੁੱਧ ਖੰਡ ਲੂਣ ਚਾਹ ਤੇਲ ਆਟਾ ਪਿਆਜ਼ ਆਲੂ ਪਾਣੀ | [150303-api-11.wav](../../out/findings/F6/clips/150303-api-11.wav) |
| N-4 | pa-IN | ਅੰਬ ਕੇਲਾ ਚੌਲ ਦੁੱਧ ਖੰਡ ਲੂਣ ਚਾਹ ਤੇਲ ਆਟਾ ਪਿਆਜ਼ ਆਲੂ ਪਾਣੀ | none | ਅੰਬ ਕੇਲਾ ਚੌਲ ਦੁੱਧ ਖੰਡ ਅੰਨ ਲੂਣ ਚਾਹ ਤੇਲ ਆਟਾ ਪਿਆਜ਼ ਆਲੂ ਪਾਣੀ | [150303-api-12.wav](../../out/findings/F6/clips/150303-api-12.wav) |
| N-5 | od-IN | ଆମ୍ବ, କଦଳୀ, ଚାଉଳ, କ୍ଷୀର, ଚିନି, ଲୁଣ, ଚା, ତେଲ, ଅଟା, ପିଆଜ, ଆଳୁ, ପାଣି. | none | ଆମ୍ବ କଦଳୀ ଚାଉଳ କ୍ଷୀର ଚିନି ଲୁଣ ଚା' ତେଲ ଅଟା ପିଆଜ ଆଳୁ ପାଣି | [150303-api-13.wav](../../out/findings/F6/clips/150303-api-13.wav) |
| N-5 | od-IN | ଆମ୍ବ କଦଳୀ ଚାଉଳ କ୍ଷୀର ଚିନି ଲୁଣ ଚା ତେଲ ଅଟା ପିଆଜ ଆଳୁ ପାଣି | none | ଆମ୍ବ କଦଳୀ ଚାଉଳ କ୍ଷୀର ଚିନି ଲୁଣ ଚା ତେଲ ଅଟା ପିଆଜ ଆଳୁ ପାଣି | [150303-api-14.wav](../../out/findings/F6/clips/150303-api-14.wav) |
| N-5 | od-IN | ଆମ୍ବ କଦଳୀ ଚାଉଳ କ୍ଷୀର ଚିନି ଲୁଣ ଚା ତେଲ ଅଟା ପିଆଜ ଆଳୁ ପାଣି | none | ଆମ୍ବ କଦଳୀ ଚାଉଳ କ୍ଷୀର ଚିନି ଲୁଣ ଚା ତେଲ ଅଟା ପିଆଜ ଆଳୁ ପାଣି | [150303-api-15.wav](../../out/findings/F6/clips/150303-api-15.wav) |

## F7. A long Tamil passage comes back without whole sentences (listen to confirm)

**Severity: High.** At about 250 and 500 characters, sentences in the text are missing from the transcript, with no warning. Later confirmed by human.

Source runs: `skill-1798449308487-1` (2026-12-28-144508-api-live). Every request and reply: [F7/evidence.json](F7/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-23 | ta-IN | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. நன்றி. | none | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது நன்றி | [144508-api-107.wav](../../out/findings/F7/clips/144508-api-107.wav) |
| N-23 | ta-IN | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. மாவு தயாராக உள்ளது. வெங்காயம் தயாராக உள்ளது. நன்றி. | none | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது சர்க்கரை தயாராக உள்ளது உப்பு தயாராக உள்ளது தேநீர் தயாராக உள்ளது எண்ணெய் தயாராக உள்ளது வெங்காயம் தயாராக உள்ளது நன்றி | [144508-api-108.wav](../../out/findings/F7/clips/144508-api-108.wav) |
| N-23 | ta-IN | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. மாவு தயாராக உள்ளது. வெங்காயம் தயாராக உள்ளது. உருளைக்கிழங்கு தயாராக உள்ளது. தண்ணீர் தயாராக உள்ளது. மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. மாவு தயாராக உள்ளது. நன்றி. | none | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. மாவு தயாராக உள்ளது. வெங்காயம் தயாராக உள்ளது. தண்ணீர் தயாராக உள்ளது. மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. என் நன்றி. | [144508-api-109.wav](../../out/findings/F7/clips/144508-api-109.wav) |

## F8. Kannada amounts lose the fifty (listen to confirm)

**Severity: Critical.** ₹1,250.50 is said as 1200.5 and ₹2,450.00 as 2400, with two voices. Three transcription modes agree. Listen to confirm.

Source runs: `skill-1798457899480-1` (2026-12-28-170819-api-live), `skill-1798458729760-1` (2026-12-28-172209-api-live). Every request and reply: [F8/evidence.json](F8/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-7 | kn-IN | ಮೊತ್ತ: ₹1,250.50. | none | ಮೊತ್ತ ಒಂದು ಸಾವಿರದ ಇನ್ನೂರು ದಶಾಂಶ ಐದು ರುಪೀಸ್ | [170819-api-43.wav](../../out/findings/F8/clips/170819-api-43.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: ₹0.75. | none | ಮೊತ್ತ ಸೊನ್ನೆ ದಶಾಂಶ ಏಳು ಐದು ರುಪೀಸ್ | [170819-api-44.wav](../../out/findings/F8/clips/170819-api-44.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: ₹99.05. | none | ಮೊತ್ತ ತೊಂಬತ್ತೊಂಬತ್ತು ದಶಾಂಶ ಸೊನ್ನೆ ಐದು ರುಪೀಸ್ | [170819-api-45.wav](../../out/findings/F8/clips/170819-api-45.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: ₹10,05,000. | none | ಮೊತ್ತ ಹತ್ತು ಲಕ್ಷದ ಐದು ಸಾವಿರದ ರುಪೀಸ್ | [170819-api-46.wav](../../out/findings/F8/clips/170819-api-46.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: ₹1,00,00,001. | none | ಮೊತ್ತ ಒಂದು ಕೋಟಿ ಒಂದು ರುಪೀಸ್ | [170819-api-47.wav](../../out/findings/F8/clips/170819-api-47.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: ₹2,450.00. | none | ಮೊತ್ತ ಎರಡು ಸಾವಿರದ ನಾನ್ನೂರು ರುಪೀಸ್ | [170819-api-48.wav](../../out/findings/F8/clips/170819-api-48.wav) |
| N-29 | kn-IN | ಮೊತ್ತ: ₹1,250.50. | none | ಮೊತ್ತ ಒಂದು ಸಾವಿರದ ಇನ್ನೂರು ದಶಾಂಶ ಐದು ರುಪೀಸ್ | [172209-api-135.wav](../../out/findings/F8/clips/172209-api-135.wav) |
| N-29 | kn-IN | ಮೊತ್ತ: ₹0.75. | none | ಮೊತ್ತ ಸೊನ್ನೆ ದಶಾಂಶ ಏಳು ಐದು ರುಪೀಸ್ | [172209-api-136.wav](../../out/findings/F8/clips/172209-api-136.wav) |
| N-29 | kn-IN | ಮೊತ್ತ: ₹99.05. | none | ಮೊತ್ತ ತೊಂಬತ್ತೊಂಬತ್ತು ದಶಾಂಶ ಸೊನ್ನೆ ಐದು ರುಪೀಸ್ | [172209-api-137.wav](../../out/findings/F8/clips/172209-api-137.wav) |
| N-29 | kn-IN | ಮೊತ್ತ: ₹10,05,000. | none | ಮೊತ್ತ ಹತ್ತು ಲಕ್ಷದ ಐದು ಸಾವಿರದ ರುಪೀಸ್ | [172209-api-138.wav](../../out/findings/F8/clips/172209-api-138.wav) |
| N-29 | kn-IN | ಮೊತ್ತ: ₹1,00,00,001. | none | ಮೊತ್ತ ಒಂದು ಕೋಟಿ ಒಂದು ರುಪೀಸ್ | [172209-api-139.wav](../../out/findings/F8/clips/172209-api-139.wav) |
| N-29 | kn-IN | ಮೊತ್ತ: ₹2,450.00. | none | ಮೊತ್ತ ಎರಡು ಸಾವಿರದ ನಾನ್ನೂರು ರುಪೀಸ್ | [172209-api-140.wav](../../out/findings/F8/clips/172209-api-140.wav) |

## F9. The dictionary boundary bug also happens in Malayalam and Odia

**Severity: Critical.** Extends F1: an entry rewrites the inside of a longer word. The control without a dictionary is correct.

Source runs: `skill-1798457899480-1` (2026-12-28-170819-api-live). Every request and reply: [F9/evidence.json](F9/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-45 | ml-IN | രാമായണം വായിക്കാം. | രാമ → മാങ്ങ | മാങ്ങായണം വായിക്കാം | [170819-api-261.wav](../../out/findings/F9/clips/170819-api-261.wav) |
| N-45 | ml-IN | രാമായണം വായിക്കാം. | none | രാമായണം വായിക്കാം | [170819-api-262.wav](../../out/findings/F9/clips/170819-api-262.wav) |
| N-45 | ml-IN | രാമ രാമായണം വായിക്കാം. | രാമ → മാങ്ങ | മാങ്ങ മാങ്ങായണം വായിക്കാം. | [170819-api-263.wav](../../out/findings/F9/clips/170819-api-263.wav) |
| N-46 | od-IN | ରାମାୟଣ ପଢ଼ିବା। | ରାମ → ଆମ୍ବ | ଆମ୍ବାୟଣ ପଢ଼ିବା | [170819-api-267.wav](../../out/findings/F9/clips/170819-api-267.wav) |
| N-46 | od-IN | ରାମାୟଣ ପଢ଼ିବା। | none | ରାମାୟଣ ପଢ଼ିବା | [170819-api-268.wav](../../out/findings/F9/clips/170819-api-268.wav) |
| N-46 | od-IN | ରାମ ରାମାୟଣ ପଢ଼ିବା। | ରାମ → ଆମ୍ବ | ଆମ୍ବ ଆମ୍ବାୟଣ ପଡ଼ିବା | [170819-api-269.wav](../../out/findings/F9/clips/170819-api-269.wav) |

## F10. AM and the range word are not said

**Severity: High.** 12:05 AM is said as 'twelve five' with no AM or night word in all 10 Indic languages; 00:30 becomes 'twelve thirty'; 9:45-10:15 has no 'to' in all 11.

Source runs: `skill-1798458729760-1` (2026-12-28-172209-api-live). Every request and reply: [F10/evidence.json](F10/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | Time: 12:05 AM. | none | Time twelve o five a m | [172209-api-1.wav](../../out/findings/F10/clips/172209-api-1.wav) |
| N-1 | en-IN | Time: 00:30. | none | Time twelve thirty | [172209-api-2.wav](../../out/findings/F10/clips/172209-api-2.wav) |
| N-1 | en-IN | Time: 9:45-10:15. | none | Time nine forty five ten fifteen | [172209-api-3.wav](../../out/findings/F10/clips/172209-api-3.wav) |
| N-1 | en-IN | Time: 29 February 2028. | none | Time twenty ninth February twenty twenty eight | [172209-api-4.wav](../../out/findings/F10/clips/172209-api-4.wav) |
| N-2 | hi-IN | समय: 12:05 AM. | none | समय बारह बजकर पाँच मिनट। | [172209-api-9.wav](../../out/findings/F10/clips/172209-api-9.wav) |
| N-2 | hi-IN | समय: 00:30. | none | समय बारह बजकर तीस मिनट। | [172209-api-10.wav](../../out/findings/F10/clips/172209-api-10.wav) |
| N-2 | hi-IN | समय: 9:45-10:15. | none | समय नौ बजकर पैंतालीस मिनट दस बजकर पंद्रह मिनट। | [172209-api-11.wav](../../out/findings/F10/clips/172209-api-11.wav) |
| N-2 | hi-IN | समय: 29 February 2028. | none | समय उनतीस फेब्रुअरी दो हज़ार अट्ठाईस। | [172209-api-12.wav](../../out/findings/F10/clips/172209-api-12.wav) |
| N-3 | bn-IN | সময়: 12:05 AM. | none | সময় বারোটা পাঁচ মিনিট। | [172209-api-13.wav](../../out/findings/F10/clips/172209-api-13.wav) |
| N-3 | bn-IN | সময়: 00:30. | none | সময় বারোটা ত্রিশ মিনিট | [172209-api-14.wav](../../out/findings/F10/clips/172209-api-14.wav) |
| N-3 | bn-IN | সময়: 9:45-10:15. | none | সময় নয়টা পঁয়তাল্লিশ মিনিট দশটা পনেরো মিনিট | [172209-api-15.wav](../../out/findings/F10/clips/172209-api-15.wav) |
| N-3 | bn-IN | সময়: 29 February 2028. | none | সময় ঊনত্রিশ ফেব্রুয়ারি দুই হাজার আঠাশ | [172209-api-16.wav](../../out/findings/F10/clips/172209-api-16.wav) |
| N-4 | ta-IN | நேரம்: 12:05 AM. | none | நேரம் பன்னிரெண்டு மணி ஐந்து நிமிடம் | [172209-api-17.wav](../../out/findings/F10/clips/172209-api-17.wav) |
| N-4 | ta-IN | நேரம்: 00:30. | none | நேரம் பன்னிரண்டு மணி முப்பது நிமிடம் | [172209-api-18.wav](../../out/findings/F10/clips/172209-api-18.wav) |
| N-4 | ta-IN | நேரம்: 9:45-10:15. | none | நேரம் ஒன்பது மணி நாற்பத்து ஐந்து நிமிடம் பத்து மணி பதினைந்து நிமிடம் | [172209-api-19.wav](../../out/findings/F10/clips/172209-api-19.wav) |
| N-4 | ta-IN | நேரம்: 29 February 2028. | none | நேரம் ஃபெப்ரவரி இருபத்து ஒன்பது இரண்டாயிரத்து இருபத்தி எட்டு | [172209-api-20.wav](../../out/findings/F10/clips/172209-api-20.wav) |
| N-5 | te-IN | సమయం: 12:05 AM. | none | సమయం పన్నెండు గంటల ఐదు నిమిషాలు | [172209-api-21.wav](../../out/findings/F10/clips/172209-api-21.wav) |
| N-5 | te-IN | సమయం: 00:30. | none | సమయం పన్నెండు గంటల ముప్పై నిమిషాలు | [172209-api-22.wav](../../out/findings/F10/clips/172209-api-22.wav) |
| N-5 | te-IN | సమయం: 9:45-10:15. | none | సమయం తొమ్మిది గంటల నలభై ఐదు నిమిషాలు పది గంటల పదిహేను నిమిషాలు | [172209-api-23.wav](../../out/findings/F10/clips/172209-api-23.wav) |
| N-5 | te-IN | సమయం: 29 February 2028. | none | సమయం ఫిబ్రవరి ఇరవై తొమ్మిది రెండువేల ఇరవై ఎనిమిది | [172209-api-24.wav](../../out/findings/F10/clips/172209-api-24.wav) |
| N-6 | gu-IN | સમય: 12:05 AM. | none | સમય બાર વાગ્યે પાંચ મિનિટ | [172209-api-25.wav](../../out/findings/F10/clips/172209-api-25.wav) |
| N-6 | gu-IN | સમય: 00:30. | none | સમય બાર વાગ્યે ત્રીસ મિનિટ | [172209-api-26.wav](../../out/findings/F10/clips/172209-api-26.wav) |
| N-6 | gu-IN | સમય: 9:45-10:15. | none | સમય નવ વાગ્યે પિસ્તાલીસ મિનિટ દસ વાગ્યે પંદર મિનિટ | [172209-api-27.wav](../../out/findings/F10/clips/172209-api-27.wav) |
| N-6 | gu-IN | સમય: 29 February 2028. | none | સમય ઓગણત્રીસ ફેબ્રુઆરી બે હજાર અઠ્ઠાવીસ | [172209-api-28.wav](../../out/findings/F10/clips/172209-api-28.wav) |
| N-7 | kn-IN | ಸಮಯ: 12:05 AM. | none | ಸಮಯ ಹನ್ನೆರಡು ಗಂಟೆ ಐದು ನಿಮಿಷ | [172209-api-29.wav](../../out/findings/F10/clips/172209-api-29.wav) |
| N-7 | kn-IN | ಸಮಯ: 00:30. | none | ಸಮಯ ಹನ್ನೆರಡು ಗಂಟೆ ಮೂವತ್ತು ನಿಮಿಷ | [172209-api-30.wav](../../out/findings/F10/clips/172209-api-30.wav) |
| N-7 | kn-IN | ಸಮಯ: 9:45-10:15. | none | ಸಮಯ ಒಂಬತ್ತು ಗಂಟೆ ನಲವತ್ತೈದು ನಿಮಿಷ ಹತ್ತು ಗಂಟೆ ಹದಿನೈದು ನಿಮಿಷ | [172209-api-31.wav](../../out/findings/F10/clips/172209-api-31.wav) |
| N-7 | kn-IN | ಸಮಯ: 29 February 2028. | none | ಸಮಯ ಫೆಬ್ರವರಿ ಇಪ್ಪತ್ತೊಂಬತ್ತು ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತೆಂಟು | [172209-api-32.wav](../../out/findings/F10/clips/172209-api-32.wav) |
| N-8 | ml-IN | സമയം: 12:05 AM. | none | സമയം പന്ത്രണ്ട് മണി അഞ്ച് മിനിറ്റ് | [172209-api-33.wav](../../out/findings/F10/clips/172209-api-33.wav) |
| N-8 | ml-IN | സമയം: 00:30. | none | സമയം പന്ത്രണ്ട് മണി മുപ്പത് മിനിറ്റ് | [172209-api-34.wav](../../out/findings/F10/clips/172209-api-34.wav) |
| N-8 | ml-IN | സമയം: 9:45-10:15. | none | സമയം ഒമ്പത് മണി നാല്പത്തിയഞ്ച് മിനിറ്റ് പത്ത് മണി പതിനഞ്ച് മിനിറ്റ് | [172209-api-35.wav](../../out/findings/F10/clips/172209-api-35.wav) |
| N-8 | ml-IN | സമയം: 29 February 2028. | none | സമയം ഫെബ്രുവരി ഇരുപത്തി ഒമ്പത് രണ്ടായിരത്തി ഇരുപത്തിയെട്ട് | [172209-api-36.wav](../../out/findings/F10/clips/172209-api-36.wav) |
| N-9 | mr-IN | वेळ: 12:05 AM. | none | वेळ बारा वाजून पाच मिनिटे | [172209-api-37.wav](../../out/findings/F10/clips/172209-api-37.wav) |
| N-9 | mr-IN | वेळ: 00:30. | none | वेळ बारा वाजून तीस मिनिटे | [172209-api-38.wav](../../out/findings/F10/clips/172209-api-38.wav) |
| N-9 | mr-IN | वेळ: 9:45-10:15. | none | वेळ नऊ वाजून पंचेचाळीस मिनिटे दहा वाजून पंधरा मिनिटे | [172209-api-39.wav](../../out/findings/F10/clips/172209-api-39.wav) |
| N-9 | mr-IN | वेळ: 29 February 2028. | none | वेळ एकोणतीस फेब्रुवारी दोन हजार अठ्ठावीस | [172209-api-40.wav](../../out/findings/F10/clips/172209-api-40.wav) |
| N-10 | pa-IN | ਸਮਾਂ: 12:05 AM. | none | ਸਮਾਂ ਬਾਰਾਂ ਵੱਜ ਕੇ ਪੰਜ ਮਿੰਟ | [172209-api-41.wav](../../out/findings/F10/clips/172209-api-41.wav) |
| N-10 | pa-IN | ਸਮਾਂ: 00:30. | none | ਸਮਾਂ ਬਾਰਾਂ ਵੱਜ ਕੇ ਤੀਹ ਮਿੰਟ | [172209-api-42.wav](../../out/findings/F10/clips/172209-api-42.wav) |
| N-10 | pa-IN | ਸਮਾਂ: 9:45-10:15. | none | ਸਮਾਂ ਨੌਂ ਵੱਜ ਕੇ ਪੰਤਾਲੀ ਮਿੰਟ ਦਸ ਵੱਜ ਕੇ ਪੰਦਰਾਂ ਮਿੰਟ | [172209-api-43.wav](../../out/findings/F10/clips/172209-api-43.wav) |
| N-10 | pa-IN | ਸਮਾਂ: 29 February 2028. | none | ਸਮਾਂ ਉੱਨੱਤੀ ਫਰਵਰੀ ਦੋ ਹਜ਼ਾਰ ਅਠਾਈ। | [172209-api-44.wav](../../out/findings/F10/clips/172209-api-44.wav) |
| N-11 | od-IN | ସମୟ: 12:05 AM. | none | ସମୟ ବାରଟା ପାଞ୍ଚ ମିନିଟ୍ | [172209-api-45.wav](../../out/findings/F10/clips/172209-api-45.wav) |
| N-11 | od-IN | ସମୟ: 00:30. | none | ସମୟ ବାରଟା ତିରିଶ ମିନିଟ୍ | [172209-api-46.wav](../../out/findings/F10/clips/172209-api-46.wav) |
| N-11 | od-IN | ସମୟ: 9:45-10:15. | none | ସମୟ ନଅଟା ପଇଁଚାଳିଶ ମିନିଟ୍ ଦଶଟା ପନ୍ଦର ମିନିଟ୍ | [172209-api-47.wav](../../out/findings/F10/clips/172209-api-47.wav) |
| N-11 | od-IN | ସମୟ: 29 February 2028. | none | ସମୟ ଅଣତିରିଶ ଫେବୃଆରୀ ଦୁଇ ହଜାର ଅଠାଇଶ | [172209-api-48.wav](../../out/findings/F10/clips/172209-api-48.wav) |

## F11. A Tamil passage drops the potato sentence (listen to confirm)

**Severity: High.** Missing in three full passages, one voice at two paces. Flour is also missing in one.

Source runs: `skill-1798457899480-1` (2026-12-28-170819-api-live). Every request and reply: [F11/evidence.json](F11/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-26 | ta-IN | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. நன்றி. | none | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது சர்க்கரை தயாராக உள்ளது உப்பு தயாராக உள்ளது நன்றி | [170819-api-155.wav](../../out/findings/F11/clips/170819-api-155.wav) |
| N-26 | ta-IN | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. மாவு தயாராக உள்ளது. வெங்காயம் தயாராக உள்ளது. உருளைக்கிழங்கு தயாராக உள்ளது. தண்ணீர் தயாராக உள்ளது. நன்றி. | none | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது சர்க்கரை தயாராக உள்ளது உப்பு தயாராக உள்ளது தேநீர் தயாராக உள்ளது எண்ணெய் தயாராக உள்ளது மயிர் தயாராக உள்ளது வெங்காயம் தயாராக உள்ளது தண்ணீர் தயாராக உள்ளது நன்றி | [170819-api-156.wav](../../out/findings/F11/clips/170819-api-156.wav) |
| N-26 | ta-IN | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. மாவு தயாராக உள்ளது. வெங்காயம் தயாராக உள்ளது. உருளைக்கிழங்கு தயாராக உள்ளது. தண்ணீர் தயாராக உள்ளது. நன்றி. | none | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது சர்க்கரை தயாராக உள்ளது உப்பு தயாராக உள்ளது தேநீர் தயாராக உள்ளது எண்ணெய் தயாராக உள்ளது மாவு தயாராக உள்ளது வெங்காயம் தயாராக உள்ளது தண்ணீர் தயாராக உள்ளது நன்றி | [170819-api-157.wav](../../out/findings/F11/clips/170819-api-157.wav) |
| N-26 | ta-IN | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீர் தயாராக உள்ளது. எண்ணெய் தயாராக உள்ளது. மாவு தயாராக உள்ளது. வெங்காயம் தயாராக உள்ளது. உருளைக்கிழங்கு தயாராக உள்ளது. தண்ணீர் தயாராக உள்ளது. நன்றி. | none | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது சர்க்கரை தயாராக உள்ளது உப்பு தயாராக உள்ளது தேநீர் தயாராக உள்ளது எண்ணெய் தயாராக உள்ளது மாவு தயாராக உள்ளது வெங்காயம் தயாராக உள்ளது தண்ணீர் தயாராக உள்ளது நன்றி | [170819-api-158.wav](../../out/findings/F11/clips/170819-api-158.wav) |

## F12. Long numbers may be said with a digit missing or extra (listen to confirm)

**Severity: Critical.** 21 clips where every transcription disagrees with the text, e.g. Tamil 0007 heard as 007 in two clips of one voice. 17 more mismatches were transcriber errors.

Source runs: `skill-1798457899480-1` (2026-12-28-170819-api-live), `skill-1798458729760-1` (2026-12-28-172209-api-live). Every request and reply: [F12/evidence.json](F12/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Number: 0007. | none | Number zero zero zero seven | [170819-api-73.wav](../../out/findings/F12/clips/170819-api-73.wav) |
| N-12 | en-IN | Number: 99999 00000. | none | Number nine nine nine nine nine zero zero zero zero zero | [170819-api-74.wav](../../out/findings/F12/clips/170819-api-74.wav) |
| N-12 | en-IN | Number: 98450 12345. | none | Number nine eight four five zero one two three four five | [170819-api-75.wav](../../out/findings/F12/clips/170819-api-75.wav) |
| N-12 | en-IN | Number: 5020 0034 1000 0078. | none | Number five zero two zero zero zero three four one zero zero zero zero zero seven eight | [170819-api-76.wav](../../out/findings/F12/clips/170819-api-76.wav) |
| N-12 | en-IN | Number: 560 001. | none | Number five six zero zero zero one | [170819-api-77.wav](../../out/findings/F12/clips/170819-api-77.wav) |
| N-12 | en-IN | Number: +91 80000 00001. | none | Number plus nine one eight zero zero zero zero zero zero zero one | [170819-api-78.wav](../../out/findings/F12/clips/170819-api-78.wav) |
| N-13 | hi-IN | नंबर: 0007. | none | नंबर शून्य शून्य शून्य सात | [170819-api-79.wav](../../out/findings/F12/clips/170819-api-79.wav) |
| N-13 | hi-IN | नंबर: 99999 00000. | none | नंबर नौ नौ नौ नौ नौ शून्य शून्य शून्य शून्य शून्य। | [170819-api-80.wav](../../out/findings/F12/clips/170819-api-80.wav) |
| N-13 | hi-IN | नंबर: 98450 12345. | none | नंबर नौ आठ चार पाँच शून्य एक दो तीन चार पाँच | [170819-api-81.wav](../../out/findings/F12/clips/170819-api-81.wav) |
| N-13 | hi-IN | नंबर: 5020 0034 1000 0078. | none | नंबर पाँच शून्य दो शून्य शून्य शून्य तीन चार एक शून्य शून्य शून्य शून्य सात आठ | [170819-api-82.wav](../../out/findings/F12/clips/170819-api-82.wav) |
| N-13 | hi-IN | नंबर: 560 001. | none | नंबर पाँच छः शून्य शून्य शून्य एक | [170819-api-83.wav](../../out/findings/F12/clips/170819-api-83.wav) |
| N-13 | hi-IN | नंबर: +91 80000 00001. | none | नंबर प्लस नौ एक आठ शून्य शून्य शून्य शून्य शून्य शून्य एक | [170819-api-84.wav](../../out/findings/F12/clips/170819-api-84.wav) |
| N-14 | bn-IN | নম্বর: 0007. | none | নম্বর শূন্য শূন্য শূন্য সাত। | [170819-api-85.wav](../../out/findings/F12/clips/170819-api-85.wav) |
| N-14 | bn-IN | নম্বর: 99999 00000. | none | নম্বর নয় নয় নয় নয় নয় শূন্য শূন্য শূন্য শূন্য শূন্য | [170819-api-86.wav](../../out/findings/F12/clips/170819-api-86.wav) |
| N-14 | bn-IN | নম্বর: 98450 12345. | none | নম্বর নয় আট চার পাঁচ শূন্য এক দুই তিন চার পাঁচ | [170819-api-87.wav](../../out/findings/F12/clips/170819-api-87.wav) |
| N-14 | bn-IN | নম্বর: 5020 0034 1000 0078. | none | নম্বর পাঁচ শূন্য দুই শূন্য শূন্য শূন্য তিন চার এক শূন্য শূন্য শূন্য শূন্য শূন্য সাত আট | [170819-api-88.wav](../../out/findings/F12/clips/170819-api-88.wav) |
| N-14 | bn-IN | নম্বর: 560 001. | none | নম্বর পাঁচ ছয় শূন্য শূন্য শূন্য এক | [170819-api-89.wav](../../out/findings/F12/clips/170819-api-89.wav) |
| N-14 | bn-IN | নম্বর: +91 80000 00001. | none | নম্বর প্লাস নয় এক আট শূন্য শূন্য শূন্য শূন্য শূন্য শূন্য শূন্য শূন্য এক | [170819-api-90.wav](../../out/findings/F12/clips/170819-api-90.wav) |
| N-15 | ta-IN | எண்: 0007. | none | எண் பூஜ்ஜியம் பூஜ்ஜியம் ஏழு | [170819-api-91.wav](../../out/findings/F12/clips/170819-api-91.wav) |
| N-15 | ta-IN | எண்: 99999 00000. | none | எண் ஒன்பது ஒன்பது ஒன்பது ஒன்பது பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் | [170819-api-92.wav](../../out/findings/F12/clips/170819-api-92.wav) |
| N-15 | ta-IN | எண்: 98450 12345. | none | எண் ஒன்பது எட்டு நான்கு ஐந்து பூஜ்ஜியம் ஒன்று இரண்டு மூன்று நான்கு ஐந்து | [170819-api-93.wav](../../out/findings/F12/clips/170819-api-93.wav) |
| N-15 | ta-IN | எண்: 5020 0034 1000 0078. | none | எண் ஐந்து பூஜ்ஜியம் இரண்டு பூஜ்ஜியம் பூஜ்ஜியம் மூன்று நான்கு ஒன்று பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் ஏழு எட்டு | [170819-api-94.wav](../../out/findings/F12/clips/170819-api-94.wav) |
| N-15 | ta-IN | எண்: 560 001. | none | எண் ஐந்து ஆறு பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் ஒன்று | [170819-api-95.wav](../../out/findings/F12/clips/170819-api-95.wav) |
| N-15 | ta-IN | எண்: +91 80000 00001. | none | எண் பிளஸ் ஒன்பது ஒன்று எட்டு பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம்பூஜ்ஜியம் ஒன்று | [170819-api-96.wav](../../out/findings/F12/clips/170819-api-96.wav) |
| N-16 | te-IN | నంబర్: 0007. | none | నెంబర్ సున్నా సున్నా సున్నా ఏడు | [170819-api-97.wav](../../out/findings/F12/clips/170819-api-97.wav) |
| N-16 | te-IN | నంబర్: 99999 00000. | none | నెంబర్ తొమ్మిది తొమ్మిది తొమ్మిది తొమ్మిది తొమ్మిది సున్నా సున్నా సున్నా సున్నా సున్నా | [170819-api-98.wav](../../out/findings/F12/clips/170819-api-98.wav) |
| N-16 | te-IN | నంబర్: 98450 12345. | none | నంబర్ తొమ్మిది ఎనిమిది నాలుగు ఐదు సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు | [170819-api-99.wav](../../out/findings/F12/clips/170819-api-99.wav) |
| N-16 | te-IN | నంబర్: 5020 0034 1000 0078. | none | నెంబర్ ఐదు సున్నా రెండు సున్నా సున్నా సున్నా మూడు నాలుగు ఒకటి సున్నా సున్నా సున్నా సున్నా సున్నా ఏడు ఎనిమిది | [170819-api-100.wav](../../out/findings/F12/clips/170819-api-100.wav) |
| N-16 | te-IN | నంబర్: 560 001. | none | నంబర్ ఐదు ఆరు సున్నా సున్నా సున్నా ఒకటి | [170819-api-101.wav](../../out/findings/F12/clips/170819-api-101.wav) |
| N-16 | te-IN | నంబర్: +91 80000 00001. | none | నంబర్ ప్లస్ తొమ్మిది ఒకటి ఎనిమిది సున్నా సున్నా సున్నా సున్నా సున్నా సున్నా సున్నా ఒకటి | [170819-api-102.wav](../../out/findings/F12/clips/170819-api-102.wav) |
| N-17 | gu-IN | નંબર: 0007. | none | નંબર શૂન્ય શૂન્ય શૂન્ય સાત | [170819-api-103.wav](../../out/findings/F12/clips/170819-api-103.wav) |
| N-17 | gu-IN | નંબર: 99999 00000. | none | નંબર નવ નવ નવ નવ નવ શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય | [170819-api-104.wav](../../out/findings/F12/clips/170819-api-104.wav) |
| N-17 | gu-IN | નંબર: 98450 12345. | none | નંબર નવ આઠ ચાર પાંચ શૂન્ય એક બે ત્રણ ચાર પાંચ | [170819-api-105.wav](../../out/findings/F12/clips/170819-api-105.wav) |
| N-17 | gu-IN | નંબર: 5020 0034 1000 0078. | none | નંબર પાંચ શૂન્ય બે શૂન્ય શૂન્ય શૂન્ય ત્રણ ચાર એક શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય સાત આઠ | [170819-api-106.wav](../../out/findings/F12/clips/170819-api-106.wav) |
| N-17 | gu-IN | નંબર: 560 001. | none | નંબર પાંચ છ શૂન્ય શૂન્ય શૂન્ય એક | [170819-api-107.wav](../../out/findings/F12/clips/170819-api-107.wav) |
| N-17 | gu-IN | નંબર: +91 80000 00001. | none | નંબર પ્લસ નવ એક આઠ શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય એક | [170819-api-108.wav](../../out/findings/F12/clips/170819-api-108.wav) |
| N-18 | kn-IN | ಸಂಖ್ಯೆ: 0007. | none | ಸಂಖ್ಯೆ ಸೊ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಏಳು | [170819-api-109.wav](../../out/findings/F12/clips/170819-api-109.wav) |
| N-18 | kn-IN | ಸಂಖ್ಯೆ: 99999 00000. | none | ಸಂಖ್ಯೆ ಒಂಬತ್ತು ಒಂಬತ್ತು ಒಂಬತ್ತು ಒಂಬತ್ತು ಒಂಬತ್ತು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ | [170819-api-110.wav](../../out/findings/F12/clips/170819-api-110.wav) |
| N-18 | kn-IN | ಸಂಖ್ಯೆ: 98450 12345. | none | ಸಂಖ್ಯೆ ಒಂಬತ್ತು ಎಂಟು ನಾಲ್ಕು ಐದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು | [170819-api-111.wav](../../out/findings/F12/clips/170819-api-111.wav) |
| N-18 | kn-IN | ಸಂಖ್ಯೆ: 5020 0034 1000 0078. | none | ಸಂಖ್ಯೆ ಐದು ಸೊನ್ನೆ ಎರಡು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಮೂರು ನಾಲ್ಕು ಒಂದು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಏಳು ಎಂಟು | [170819-api-112.wav](../../out/findings/F12/clips/170819-api-112.wav) |
| N-18 | kn-IN | ಸಂಖ್ಯೆ: 560 001. | none | ಸಂಖ್ಯೆ ಐದು ಆರು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಒಂದು | [170819-api-113.wav](../../out/findings/F12/clips/170819-api-113.wav) |
| N-18 | kn-IN | ಸಂಖ್ಯೆ: +91 80000 00001. | none | ಸಂಖ್ಯೆ ಪ್ಲಸ್ ಒಂಬತ್ತು ಒಂದು ಎಂಟು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಒಂದು | [170819-api-114.wav](../../out/findings/F12/clips/170819-api-114.wav) |
| N-19 | ml-IN | നമ്പർ: 0007. | none | നമ്പർ പൂജ്യം പൂജ്യം പൂജ്യം ഏഴ് | [170819-api-115.wav](../../out/findings/F12/clips/170819-api-115.wav) |
| N-19 | ml-IN | നമ്പർ: 99999 00000. | none | നമ്പർ ഒമ്പത് ഒമ്പത് ഒമ്പത് ഒമ്പത് ഒമ്പത് പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം | [170819-api-116.wav](../../out/findings/F12/clips/170819-api-116.wav) |
| N-19 | ml-IN | നമ്പർ: 98450 12345. | none | നമ്പർ ഒമ്പത് എട്ട് നാല് അഞ്ച് പൂജ്യം ഒന്ന് രണ്ട് മൂന്ന് നാല് അഞ്ച് | [170819-api-117.wav](../../out/findings/F12/clips/170819-api-117.wav) |
| N-19 | ml-IN | നമ്പർ: 5020 0034 1000 0078. | none | നമ്പർ അഞ്ച് പൂജ്യം രണ്ട് പൂജ്യം പൂജ്യം മൂന്ന് നാല് ഒന്ന് പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം ഏഴ് എട്ട് | [170819-api-118.wav](../../out/findings/F12/clips/170819-api-118.wav) |
| N-19 | ml-IN | നമ്പർ: 560 001. | none | നമ്പർ അഞ്ച് ആറ് പൂജ്യം പൂജ്യം പൂജ്യം ഒന്ന് | [170819-api-119.wav](../../out/findings/F12/clips/170819-api-119.wav) |
| N-19 | ml-IN | നമ്പർ: +91 80000 00001. | none | നമ്പർ പ്ലസ് ഒമ്പത് ഒന്ന് എട്ട് പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യമൊന്ന് | [170819-api-120.wav](../../out/findings/F12/clips/170819-api-120.wav) |
| N-20 | mr-IN | क्रमांक: 0007. | none | क्रमांक शून्य शून्य शून्य सात | [170819-api-121.wav](../../out/findings/F12/clips/170819-api-121.wav) |
| N-20 | mr-IN | क्रमांक: 99999 00000. | none | क्रमांक नऊ नऊ नऊ नऊ नऊ शून्य शून्य शून्य शून्य शून्य शून्य | [170819-api-122.wav](../../out/findings/F12/clips/170819-api-122.wav) |
| N-20 | mr-IN | क्रमांक: 98450 12345. | none | क्रमांक नऊ आठ चार पाच शून्य एक दोन तीन चार पाच | [170819-api-123.wav](../../out/findings/F12/clips/170819-api-123.wav) |
| N-20 | mr-IN | क्रमांक: 5020 0034 1000 0078. | none | क्रमांक पाच शून्य दोन शून्य शून्य शून्य तीन चार एक शून्य शून्य शून्य शून्य शून्य शून्य सात आठ | [170819-api-124.wav](../../out/findings/F12/clips/170819-api-124.wav) |
| N-20 | mr-IN | क्रमांक: 560 001. | none | क्रमांक पाच सहा शून्य शून्य शून्य एक | [170819-api-125.wav](../../out/findings/F12/clips/170819-api-125.wav) |
| N-20 | mr-IN | क्रमांक: +91 80000 00001. | none | क्रमांक प्लस नऊ एक आठ शून्य शून्य शून्य शून्य शून्य शून्य शून्य एक | [170819-api-126.wav](../../out/findings/F12/clips/170819-api-126.wav) |
| N-21 | pa-IN | ਨੰਬਰ: 0007. | none | ਨੰਬਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸੱਤ। | [170819-api-127.wav](../../out/findings/F12/clips/170819-api-127.wav) |
| N-21 | pa-IN | ਨੰਬਰ: 99999 00000. | none | ਨੰਬਰ ਨੌਂ ਨੌਂ ਨੌਂ ਨੌਂ ਨੌਂ ਸਿਫਰ ਸਿਫਰ ਸਿਫਰ ਸਿਫਰ ਸਿਫਰ। | [170819-api-128.wav](../../out/findings/F12/clips/170819-api-128.wav) |
| N-21 | pa-IN | ਨੰਬਰ: 98450 12345. | none | ਨੰਬਰ ਨੌਂ ਅੱਠ ਚਾਰ ਪੰਜ ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਤਿੰਨ ਚਾਰ ਪੰਜ। | [170819-api-129.wav](../../out/findings/F12/clips/170819-api-129.wav) |
| N-21 | pa-IN | ਨੰਬਰ: 5020 0034 1000 0078. | none | ਨੰਬਰ ਪੰਜ ਸਿਫ਼ਰ ਦੋ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਤਿੰਨ ਚਾਰ ਇੱਕ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸੱਤ ਅੱਠ। | [170819-api-130.wav](../../out/findings/F12/clips/170819-api-130.wav) |
| N-21 | pa-IN | ਨੰਬਰ: 560 001. | none | ਨੰਬਰ ਪੰਜ ਛੇ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਇੱਕ | [170819-api-131.wav](../../out/findings/F12/clips/170819-api-131.wav) |
| N-21 | pa-IN | ਨੰਬਰ: +91 80000 00001. | none | ਨੰਬਰ ਪਲੱਸ ਨੌਂ ਇੱਕ ਅੱਠ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਇੱਕ | [170819-api-132.wav](../../out/findings/F12/clips/170819-api-132.wav) |
| N-22 | od-IN | ନମ୍ବର: 0007. | none | ନମ୍ବର ଶୂନ ଶୂନ ଶୂନ ସାତ | [170819-api-133.wav](../../out/findings/F12/clips/170819-api-133.wav) |
| N-22 | od-IN | ନମ୍ବର: 99999 00000. | none | ନମ୍ବର ନଅ ନଅ ନଅ ନଅ ନଅ ଶୂନ ଶୂନ ଶୂନ ଶୂନ | [170819-api-134.wav](../../out/findings/F12/clips/170819-api-134.wav) |
| N-22 | od-IN | ନମ୍ବର: 98450 12345. | none | ନମ୍ବର ନଅ ଆଠ ଚାରି ପାଞ୍ଚ ଶୂନ ଏକ ଦୁଇ ତିନି ଚାରି ପାଞ୍ଚ | [170819-api-135.wav](../../out/findings/F12/clips/170819-api-135.wav) |
| N-22 | od-IN | ନମ୍ବର: 5020 0034 1000 0078. | none | ନମ୍ବର ପାଞ୍ଚ ଶୂନ ଦୁଇ ଶୂନ ଶୂନ ତିନି ଚାରି ଏକ ଶୂନ ଶୂନ ଶୂନ ଶୂନ ସାତ ଆଠ | [170819-api-136.wav](../../out/findings/F12/clips/170819-api-136.wav) |
| N-22 | od-IN | ନମ୍ବର: 560 001. | none | ନମ୍ବର ପାଞ୍ଚ ଛଅ ଶୂନ ଶୂନ ଶୂନ ଏକ | [170819-api-137.wav](../../out/findings/F12/clips/170819-api-137.wav) |
| N-22 | od-IN | ନମ୍ବର: +91 80000 00001. | none | ନମ୍ବର ପ୍ଲସ୍ ନଅ ଏକ ଆଠ ଶୂନ ଶୂନ ଶୂନ ଶୂନ ଶୂନ ଶୂନ ଏକ | [170819-api-138.wav](../../out/findings/F12/clips/170819-api-138.wav) |
| N-34 | en-IN | Number: 0007. | none | Number zero zero zero seven | [172209-api-165.wav](../../out/findings/F12/clips/172209-api-165.wav) |
| N-34 | en-IN | Number: 99999 00000. | none | Number nine nine nine nine nine zero zero zero zero zero | [172209-api-166.wav](../../out/findings/F12/clips/172209-api-166.wav) |
| N-34 | en-IN | Number: 98450 12345. | none | Number nine eight four five zero one two three four five | [172209-api-167.wav](../../out/findings/F12/clips/172209-api-167.wav) |
| N-34 | en-IN | Number: 5020 0034 1000 0078. | none | Number five zero two zero zero zero three four one zero zero zero zero zero seven eight | [172209-api-168.wav](../../out/findings/F12/clips/172209-api-168.wav) |
| N-34 | en-IN | Number: 560 001. | none | Number five six zero zero zero one | [172209-api-169.wav](../../out/findings/F12/clips/172209-api-169.wav) |
| N-34 | en-IN | Number: +91 80000 00001. | none | Number plus nine one eight zero zero zero zero zero zero zero one | [172209-api-170.wav](../../out/findings/F12/clips/172209-api-170.wav) |
| N-35 | hi-IN | नंबर: 0007. | none | नंबर शून्य शून्य शून्य सात | [172209-api-171.wav](../../out/findings/F12/clips/172209-api-171.wav) |
| N-35 | hi-IN | नंबर: 99999 00000. | none | नंबर नौ नौ नौ नौ नौ शून्य शून्य शून्य शून्य शून्य। | [172209-api-172.wav](../../out/findings/F12/clips/172209-api-172.wav) |
| N-35 | hi-IN | नंबर: 98450 12345. | none | नंबर नौ आठ चार पाँच शून्य एक दो तीन चार पाँच | [172209-api-173.wav](../../out/findings/F12/clips/172209-api-173.wav) |
| N-35 | hi-IN | नंबर: 5020 0034 1000 0078. | none | नंबर पाँच शून्य दो शून्य शून्य शून्य तीन चार एक शून्य शून्य शून्य शून्य शून्य शून्य सात आठ | [172209-api-174.wav](../../out/findings/F12/clips/172209-api-174.wav) |
| N-35 | hi-IN | नंबर: 560 001. | none | नंबर पाँच छः शून्य शून्य शून्य एक | [172209-api-175.wav](../../out/findings/F12/clips/172209-api-175.wav) |
| N-35 | hi-IN | नंबर: +91 80000 00001. | none | नंबर प्लस नौ एक आठ शून्य शून्य शून्य शून्य शून्य शून्य एक | [172209-api-176.wav](../../out/findings/F12/clips/172209-api-176.wav) |
| N-36 | bn-IN | নম্বর: 0007. | none | নম্বর শূন্য শূন্য শূন্য সাত | [172209-api-177.wav](../../out/findings/F12/clips/172209-api-177.wav) |
| N-36 | bn-IN | নম্বর: 99999 00000. | none | নাম্বার নয় নয় নয় নয় নয় শূন্য শূন্য শূন্য শূন্য শূন্য | [172209-api-178.wav](../../out/findings/F12/clips/172209-api-178.wav) |
| N-36 | bn-IN | নম্বর: 98450 12345. | none | নম্বর নয় আট চার পাঁচ শূন্য এক দুই তিন চার পাঁচ | [172209-api-179.wav](../../out/findings/F12/clips/172209-api-179.wav) |
| N-36 | bn-IN | নম্বর: 5020 0034 1000 0078. | none | নাম্বার পাঁচ শূন্য দুই শূন্য শূন্য শূন্য তিন চার এক শূন্য শূন্য শূন্য শূন্য শূন্য শূন্য সাত আট | [172209-api-180.wav](../../out/findings/F12/clips/172209-api-180.wav) |
| N-36 | bn-IN | নম্বর: 560 001. | none | নাম্বার পাঁচ ছয় শূন্য শূন্য শূন্য এক | [172209-api-181.wav](../../out/findings/F12/clips/172209-api-181.wav) |
| N-36 | bn-IN | নম্বর: +91 80000 00001. | none | নম্বর প্লাস নয় এক আট শূন্য শূন্য শূন্য শূন্য শূন্য শূন্য শূন্য এক | [172209-api-182.wav](../../out/findings/F12/clips/172209-api-182.wav) |
| N-37 | ta-IN | எண்: 0007. | none | எண் பூஜ்ஜியம் பூஜ்ஜியம் ஏழு | [172209-api-183.wav](../../out/findings/F12/clips/172209-api-183.wav) |
| N-37 | ta-IN | எண்: 99999 00000. | none | எண் ஒன்பது ஒன்பது ஒன்பது ஒன்பது ஒன்பது பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் | [172209-api-184.wav](../../out/findings/F12/clips/172209-api-184.wav) |
| N-37 | ta-IN | எண்: 98450 12345. | none | எண் ஒன்பது எட்டு நான்கு ஐந்து பூஜ்ஜியம் ஒன்று இரண்டு மூன்று நான்கு ஐந்து | [172209-api-185.wav](../../out/findings/F12/clips/172209-api-185.wav) |
| N-37 | ta-IN | எண்: 5020 0034 1000 0078. | none | எண் ஐந்து பூஜ்ஜியம் இரண்டு பூஜ்ஜியம் பூஜ்ஜியம் மூன்று நான்கு ஒன்று பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் ஏழு எட்டு | [172209-api-186.wav](../../out/findings/F12/clips/172209-api-186.wav) |
| N-37 | ta-IN | எண்: 560 001. | none | எண் ஐந்து ஆறு பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் ஒன்று | [172209-api-187.wav](../../out/findings/F12/clips/172209-api-187.wav) |
| N-37 | ta-IN | எண்: +91 80000 00001. | none | என் பிளஸ் ஒன்பது ஒன்று எட்டு பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் பூஜியம் பூஜ்ஜியம் ஒன்று | [172209-api-188.wav](../../out/findings/F12/clips/172209-api-188.wav) |
| N-38 | te-IN | నంబర్: 0007. | none | నెంబర్ సున్నా సున్నా సున్నా ఏడు | [172209-api-189.wav](../../out/findings/F12/clips/172209-api-189.wav) |
| N-38 | te-IN | నంబర్: 99999 00000. | none | నంబర్ తొమ్మిది తొమ్మిది తొమ్మిది తొమ్మిది సున్నా సున్నా సున్నా సున్నా సున్నా | [172209-api-190.wav](../../out/findings/F12/clips/172209-api-190.wav) |
| N-38 | te-IN | నంబర్: 98450 12345. | none | నెంబర్ తొమ్మిది ఎనిమిది నాలుగు ఐదు సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు | [172209-api-191.wav](../../out/findings/F12/clips/172209-api-191.wav) |
| N-38 | te-IN | నంబర్: 5020 0034 1000 0078. | none | నెంబర్ ఐదు సున్నా రెండు సున్నా సున్నా సున్నా మూడు నాలుగు ఒకటి సున్నా సున్నా సున్నా సున్నా సున్నా ఏడు ఎనిమిది | [172209-api-192.wav](../../out/findings/F12/clips/172209-api-192.wav) |
| N-38 | te-IN | నంబర్: 560 001. | none | నెంబర్ ఐదు ఆరు సున్నా సున్నా సున్నా ఒకటి | [172209-api-193.wav](../../out/findings/F12/clips/172209-api-193.wav) |
| N-38 | te-IN | నంబర్: +91 80000 00001. | none | నంబర్ ప్లస్ తొమ్మిది ఒకటి ఎనిమిది సున్నా సున్నా సున్నా సున్నా సున్నా సున్నా సున్నా ఒకటి | [172209-api-194.wav](../../out/findings/F12/clips/172209-api-194.wav) |
| N-39 | gu-IN | નંબર: 0007. | none | નંબર શૂન્ય શૂન્ય શૂન્ય સાત | [172209-api-195.wav](../../out/findings/F12/clips/172209-api-195.wav) |
| N-39 | gu-IN | નંબર: 99999 00000. | none | નંબર નવ નવ નવ નવ નવ શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય | [172209-api-196.wav](../../out/findings/F12/clips/172209-api-196.wav) |
| N-39 | gu-IN | નંબર: 98450 12345. | none | નંબર નવ આઠ ચાર પાંચ શૂન્ય એક બે ત્રણ ચાર પાંચ | [172209-api-197.wav](../../out/findings/F12/clips/172209-api-197.wav) |
| N-39 | gu-IN | નંબર: 5020 0034 1000 0078. | none | નંબર પાંચ શૂન્ય બે શૂન્ય શૂન્ય શૂન્ય ત્રણ ચાર એક શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય સાત આઠ | [172209-api-198.wav](../../out/findings/F12/clips/172209-api-198.wav) |
| N-39 | gu-IN | નંબર: 560 001. | none | નંબર પાંચ છ શૂન્ય શૂન્ય શૂન્ય એક | [172209-api-199.wav](../../out/findings/F12/clips/172209-api-199.wav) |
| N-39 | gu-IN | નંબર: +91 80000 00001. | none | નંબર પ્લસ નવ એક આઠ શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય શૂન્ય એક | [172209-api-200.wav](../../out/findings/F12/clips/172209-api-200.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: 0007. | none | ಸಂಖ್ಯೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಏಳು | [172209-api-201.wav](../../out/findings/F12/clips/172209-api-201.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: 99999 00000. | none | ಸಂಖ್ಯೆ ಒಂಬತ್ತು ಒಂಬತ್ತು ಒಂಬತ್ತು ಒಂಬತ್ತು ಒಂಬತ್ತು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ | [172209-api-202.wav](../../out/findings/F12/clips/172209-api-202.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: 98450 12345. | none | ಸಂಖ್ಯೆ ಒಂಬತ್ತು ಎಂಟು ನಾಲ್ಕು ಐದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು | [172209-api-203.wav](../../out/findings/F12/clips/172209-api-203.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: 5020 0034 1000 0078. | none | ಸಂಖ್ಯೆ ಐದು ಸೊನ್ನೆ ಎರಡು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಮೂರು ನಾಲ್ಕು ಒಂದು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಏಳು ಏಳು ಎಂಟು | [172209-api-204.wav](../../out/findings/F12/clips/172209-api-204.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: 560 001. | none | ಸಂಖ್ಯೆ ಐದು ಆರು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಒಂದು | [172209-api-205.wav](../../out/findings/F12/clips/172209-api-205.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: +91 80000 00001. | none | ಸಂಖ್ಯೆ ಪ್ಲಸ್ ಒಂಬತ್ತು ಒಂದು ಎಂಟು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಒಂದು | [172209-api-206.wav](../../out/findings/F12/clips/172209-api-206.wav) |
| N-41 | ml-IN | നമ്പർ: 0007. | none | നമ്പർ പൂജ്യം പൂജ്യം പൂജ്യം ഏഴ് | [172209-api-207.wav](../../out/findings/F12/clips/172209-api-207.wav) |
| N-41 | ml-IN | നമ്പർ: 99999 00000. | none | നമ്പർ ഒമ്പത് ഒമ്പത് ഒമ്പത് ഒമ്പത് പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം | [172209-api-208.wav](../../out/findings/F12/clips/172209-api-208.wav) |
| N-41 | ml-IN | നമ്പർ: 98450 12345. | none | നമ്പർ ഒമ്പത് എട്ട് നാല് അഞ്ച് പൂജ്യം ഒന്ന് രണ്ട് മൂന്ന് നാല് അഞ്ച് | [172209-api-209.wav](../../out/findings/F12/clips/172209-api-209.wav) |
| N-41 | ml-IN | നമ്പർ: 5020 0034 1000 0078. | none | നമ്പർ അഞ്ച് പൂജ്യം രണ്ട് പൂജ്യം പൂജ്യം പൂജ്യം മൂന്ന് നാല് ഒന്ന് പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം ഏഴ് എട്ട് | [172209-api-210.wav](../../out/findings/F12/clips/172209-api-210.wav) |
| N-41 | ml-IN | നമ്പർ: 560 001. | none | നമ്പർ അഞ്ച് ആറ് പൂജ്യം പൂജ്യം പൂജ്യം ഒന്ന് | [172209-api-211.wav](../../out/findings/F12/clips/172209-api-211.wav) |
| N-41 | ml-IN | നമ്പർ: +91 80000 00001. | none | നമ്പർ പ്ലസ് ഒമ്പത് ഒന്ന് എട്ട് പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം പൂജ്യം ഒന്ന് | [172209-api-212.wav](../../out/findings/F12/clips/172209-api-212.wav) |
| N-42 | mr-IN | क्रमांक: 0007. | none | क्रमांक शून्य शून्य शून्य सात | [172209-api-213.wav](../../out/findings/F12/clips/172209-api-213.wav) |
| N-42 | mr-IN | क्रमांक: 99999 00000. | none | क्रमांक नऊ नऊ नऊ नऊ नऊ शून्य शून्य शून्य शून्य शून्य शून्य | [172209-api-214.wav](../../out/findings/F12/clips/172209-api-214.wav) |
| N-42 | mr-IN | क्रमांक: 98450 12345. | none | क्रमांक नऊ आठ चार पाच शून्य एक दोन तीन चार पाच | [172209-api-215.wav](../../out/findings/F12/clips/172209-api-215.wav) |
| N-42 | mr-IN | क्रमांक: 5020 0034 1000 0078. | none | क्रमांक पाच शून्य दोन शून्य शून्य शून्य तीन चार एक शून्य शून्य शून्य शून्य शून्य शून्य सात आठ | [172209-api-216.wav](../../out/findings/F12/clips/172209-api-216.wav) |
| N-42 | mr-IN | क्रमांक: 560 001. | none | क्रमांक पाच सहा शून्य शून्य शून्य एक | [172209-api-217.wav](../../out/findings/F12/clips/172209-api-217.wav) |
| N-42 | mr-IN | क्रमांक: +91 80000 00001. | none | क्रमांक प्लस नऊ एक आठ शून्य शून्य शून्य शून्य शून्य शून्य शून्य शून्य एक | [172209-api-218.wav](../../out/findings/F12/clips/172209-api-218.wav) |
| N-43 | pa-IN | ਨੰਬਰ: 0007. | none | ਨੰਬਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸੱਤ | [172209-api-219.wav](../../out/findings/F12/clips/172209-api-219.wav) |
| N-43 | pa-IN | ਨੰਬਰ: 99999 00000. | none | ਨੰਬਰ ਨੌਂ ਨੌਂ ਨੌਂ ਨੌਂ ਨੌਂ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ | [172209-api-220.wav](../../out/findings/F12/clips/172209-api-220.wav) |
| N-43 | pa-IN | ਨੰਬਰ: 98450 12345. | none | ਨੰਬਰ ਨੌਂ ਅੱਠ ਚਾਰ ਪੰਜ ਸਿਫਰ ਇੱਕ ਦੋ ਤਿੰਨ ਚਾਰ ਪੰਜ | [172209-api-221.wav](../../out/findings/F12/clips/172209-api-221.wav) |
| N-43 | pa-IN | ਨੰਬਰ: 5020 0034 1000 0078. | none | ਨੰਬਰ ਪੰਜ ਸਿਫ਼ਰ ਦੋ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਤਿੰਨ ਚਾਰ ਇੱਕ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸੱਤ ਅੱਠ | [172209-api-222.wav](../../out/findings/F12/clips/172209-api-222.wav) |
| N-43 | pa-IN | ਨੰਬਰ: 560 001. | none | ਨੰਬਰ ਪੰਜ ਛੇ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਇੱਕ | [172209-api-223.wav](../../out/findings/F12/clips/172209-api-223.wav) |
| N-43 | pa-IN | ਨੰਬਰ: +91 80000 00001. | none | ਨੰਬਰ ਪਲੱਸ ਨੌਂ ਇੱਕ ਅੱਠ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਇੱਕ | [172209-api-224.wav](../../out/findings/F12/clips/172209-api-224.wav) |
| N-44 | od-IN | ନମ୍ବର: 0007. | none | ନମ୍ବର ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ସାତ | [172209-api-225.wav](../../out/findings/F12/clips/172209-api-225.wav) |
| N-44 | od-IN | ନମ୍ବର: 99999 00000. | none | ନମ୍ବର ନଅ ନଅ ନଅ ନଅ ନଅ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ | [172209-api-226.wav](../../out/findings/F12/clips/172209-api-226.wav) |
| N-44 | od-IN | ନମ୍ବର: 98450 12345. | none | ନମ୍ବର ନଅ ଆଠ ଚାରି ପାଞ୍ଚ ଶୂନ୍ୟ ଏକ ଦୁଇ ତିନି ଚାରି ପାଞ୍ଚ | [172209-api-227.wav](../../out/findings/F12/clips/172209-api-227.wav) |
| N-44 | od-IN | ନମ୍ବର: 5020 0034 1000 0078. | none | ନମ୍ବର ପାଞ୍ଚ ଶୂନ ଦୁଇ ଶୂନ ଶୂନ ଶୂନ ତିନି ଚାରି ଏକ ଶୂନ ଶୂନ ଶୂନ ଶୂନ ଶୂନ ସାତ ଆଠ | [172209-api-228.wav](../../out/findings/F12/clips/172209-api-228.wav) |
| N-44 | od-IN | ନମ୍ବର: 560 001. | none | ନମ୍ବର ପାଞ୍ଚ ଛଅ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଏକ | [172209-api-229.wav](../../out/findings/F12/clips/172209-api-229.wav) |
| N-44 | od-IN | ନମ୍ବର: +91 80000 00001. | none | ନମ୍ବର ପ୍ଲସ୍ ନଅ ଏକ ଆଠ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶૂନ୍ୟ ଏକ | [172209-api-230.wav](../../out/findings/F12/clips/172209-api-230.wav) |

## F13. 5 µg is said as 5 g

**Severity: Critical.** The micro sign is dropped, so a microgram dose becomes grams. All 11 languages, two voices (Tamil: one voice), three transcription modes (Malayalam first voice says only the number).

Source runs: `skill-1798462566087-1` (2026-12-28-182543-api-live), `skill-1798462841350-1` (2026-12-28-183041-api-live). Every request and reply: [F13/evidence.json](F13/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Dose: 5 mg. | none | Dose five milligram | [182543-api-67.wav](../../out/findings/F13/clips/182543-api-67.wav) |
| N-12 | en-IN | Dose: 5 mcg. | none | Dose five m c g | [182543-api-68.wav](../../out/findings/F13/clips/182543-api-68.wav) |
| N-12 | en-IN | Dose: 5 µg. | none | Dose five G | [182543-api-69.wav](../../out/findings/F13/clips/182543-api-69.wav) |
| N-12 | en-IN | Dose: 5 μg. | none | Dose five mu g | [182543-api-70.wav](../../out/findings/F13/clips/182543-api-70.wav) |
| N-12 | en-IN | Dose: 120/80 mmHg. | none | Dose one hundred and twenty by eighty mm Hg | [182543-api-71.wav](../../out/findings/F13/clips/182543-api-71.wav) |
| N-12 | en-IN | Dose: 2 IU. | none | Dose two i u | [182543-api-72.wav](../../out/findings/F13/clips/182543-api-72.wav) |
| N-13 | hi-IN | खुराक: 5 mg. | none | खुराक पाँच मिलीग्राम। | [182543-api-73.wav](../../out/findings/F13/clips/182543-api-73.wav) |
| N-13 | hi-IN | खुराक: 5 mcg. | none | खुराक पाँच एम सी एन। | [182543-api-74.wav](../../out/findings/F13/clips/182543-api-74.wav) |
| N-13 | hi-IN | खुराक: 5 µg. | none | खुराक, पांजी। | [182543-api-75.wav](../../out/findings/F13/clips/182543-api-75.wav) |
| N-13 | hi-IN | खुराक: 5 μg. | none | खुराक पाँच म्यू जी। | [182543-api-76.wav](../../out/findings/F13/clips/182543-api-76.wav) |
| N-13 | hi-IN | खुराक: 120/80 mmHg. | none | खुराक एक सौ बीस बाय अस्सी एम एम एच जी। | [182543-api-77.wav](../../out/findings/F13/clips/182543-api-77.wav) |
| N-13 | hi-IN | खुराक: 2 IU. | none | खुराक दो आई यू। | [182543-api-78.wav](../../out/findings/F13/clips/182543-api-78.wav) |
| N-14 | bn-IN | মাত্রা: 5 mg. | none | মাত্রা পাঁচ মিলিগ্রাম | [182543-api-79.wav](../../out/findings/F13/clips/182543-api-79.wav) |
| N-14 | bn-IN | মাত্রা: 5 mcg. | none | মাত্রা পাঁচ এম সি এ। | [182543-api-80.wav](../../out/findings/F13/clips/182543-api-80.wav) |
| N-14 | bn-IN | মাত্রা: 5 µg. | none | মাত্রা পাঁচ জি | [182543-api-81.wav](../../out/findings/F13/clips/182543-api-81.wav) |
| N-14 | bn-IN | মাত্রা: 5 μg. | none | মাত্রা পাঁচ মুজি | [182543-api-82.wav](../../out/findings/F13/clips/182543-api-82.wav) |
| N-14 | bn-IN | মাত্রা: 120/80 mmHg. | none | মাত্রা একশো বিশ বাই আশি ইঞ্চি | [182543-api-83.wav](../../out/findings/F13/clips/182543-api-83.wav) |
| N-14 | bn-IN | মাত্রা: 2 IU. | none | মাত্রা দুই আই ইউ। | [182543-api-84.wav](../../out/findings/F13/clips/182543-api-84.wav) |
| N-15 | ta-IN | அளவு: 5 mg. | none | அளவு ஐந்து மில்லிகிராம் | [182543-api-85.wav](../../out/findings/F13/clips/182543-api-85.wav) |
| N-15 | ta-IN | அளவு: 5 mcg. | none | அளவு ஐந்து எம்சி | [182543-api-86.wav](../../out/findings/F13/clips/182543-api-86.wav) |
| N-15 | ta-IN | அளவு: 5 µg. | none | அளவு ஐந்து ஜி | [182543-api-87.wav](../../out/findings/F13/clips/182543-api-87.wav) |
| N-15 | ta-IN | அளவு: 5 μg. | none | அளவு ஐந்து மியூ | [182543-api-88.wav](../../out/findings/F13/clips/182543-api-88.wav) |
| N-15 | ta-IN | அளவு: 120/80 mmHg. | none | அளவு நூற்று இருபது பை எண்பது எம் எஸ் என் ஜி | [182543-api-89.wav](../../out/findings/F13/clips/182543-api-89.wav) |
| N-15 | ta-IN | அளவு: 2 IU. | none | அளவு இரண்டு ஐயூ | [182543-api-90.wav](../../out/findings/F13/clips/182543-api-90.wav) |
| N-16 | te-IN | మోతాదు: 5 mg. | none | మోతాదు ఐదు మిల్లీగ్రామ్ | [182543-api-91.wav](../../out/findings/F13/clips/182543-api-91.wav) |
| N-16 | te-IN | మోతాదు: 5 mcg. | none | మోతాదు ఐదు ఎం సి జి | [182543-api-92.wav](../../out/findings/F13/clips/182543-api-92.wav) |
| N-16 | te-IN | మోతాదు: 5 µg. | none | మోతాదు ఐదు జీ | [182543-api-93.wav](../../out/findings/F13/clips/182543-api-93.wav) |
| N-16 | te-IN | మోతాదు: 5 μg. | none | మోతాదు ఐదు మీయు | [182543-api-94.wav](../../out/findings/F13/clips/182543-api-94.wav) |
| N-16 | te-IN | మోతాదు: 120/80 mmHg. | none | మోతాదు నూట ఇరవై బై ఎనభై ఎం ఎం సి జి | [182543-api-95.wav](../../out/findings/F13/clips/182543-api-95.wav) |
| N-16 | te-IN | మోతాదు: 2 IU. | none | మోతాదు రెండు ఐ యు | [182543-api-96.wav](../../out/findings/F13/clips/182543-api-96.wav) |
| N-17 | gu-IN | માત્રા: 5 mg. | none | માત્રા પાંચ મિલિગ્રામ | [182543-api-97.wav](../../out/findings/F13/clips/182543-api-97.wav) |
| N-17 | gu-IN | માત્રા: 5 mcg. | none | માત્રા પાંચ એમ જી એફ | [182543-api-98.wav](../../out/findings/F13/clips/182543-api-98.wav) |
| N-17 | gu-IN | માત્રા: 5 µg. | none | માત્રા પાંચ જી. | [182543-api-99.wav](../../out/findings/F13/clips/182543-api-99.wav) |
| N-17 | gu-IN | માત્રા: 5 μg. | none | માત્રા પાંચ મ્યુઝિક | [182543-api-100.wav](../../out/findings/F13/clips/182543-api-100.wav) |
| N-17 | gu-IN | માત્રા: 120/80 mmHg. | none | માત્રા એક સો વીસ બાય એંસી એમ એમ એન જી જી | [182543-api-101.wav](../../out/findings/F13/clips/182543-api-101.wav) |
| N-17 | gu-IN | માત્રા: 2 IU. | none | માatra બે આઈ યુ | [182543-api-102.wav](../../out/findings/F13/clips/182543-api-102.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 mg. | none | ಪ್ರಮಾಣ ಐದು ಮಿಲಿಗ್ರಾಂ | [182543-api-103.wav](../../out/findings/F13/clips/182543-api-103.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 mcg. | none | ಪ್ರಮಾಣ ಐದು ಎಂ ಸಿ ಎಫ್ | [182543-api-104.wav](../../out/findings/F13/clips/182543-api-104.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 µg. | none | ಪ್ರಮಣ ಐದು ಜಿ | [182543-api-105.wav](../../out/findings/F13/clips/182543-api-105.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 μg. | none | ಪ್ರಮಾಣ ಐದು ಮೆಜಿ | [182543-api-106.wav](../../out/findings/F13/clips/182543-api-106.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 120/80 mmHg. | none | ಪ್ರಮಾಣ ನೂರು ಬೈ ಎಂಬತ್ತು ಎಂ ಎಂ ಎನ್ ಜಿ | [182543-api-107.wav](../../out/findings/F13/clips/182543-api-107.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 2 IU. | none | ಪ್ರಮಾಣ ಎರಡು ಐ ಯು ಯು | [182543-api-108.wav](../../out/findings/F13/clips/182543-api-108.wav) |
| N-19 | ml-IN | അളവ്: 5 mg. | none | അളവ് അഞ്ച് മില്ലിഗ്രാം | [182543-api-109.wav](../../out/findings/F13/clips/182543-api-109.wav) |
| N-19 | ml-IN | അളവ്: 5 mcg. | none | അളവ് അഞ്ച് എം സി എൻ | [182543-api-110.wav](../../out/findings/F13/clips/182543-api-110.wav) |
| N-19 | ml-IN | അളവ്: 5 µg. | none | അളവ് അഞ്ച് | [182543-api-111.wav](../../out/findings/F13/clips/182543-api-111.wav) |
| N-19 | ml-IN | അളവ്: 5 μg. | none | അളവ് അഞ്ച് മിയൂജി | [182543-api-112.wav](../../out/findings/F13/clips/182543-api-112.wav) |
| N-19 | ml-IN | അളവ്: 120/80 mmHg. | none | അളവ് ഒരുനൂറ്റി ഇരുപത് ബൈ എൺപത് എം ജി | [182543-api-113.wav](../../out/findings/F13/clips/182543-api-113.wav) |
| N-19 | ml-IN | അളവ്: 2 IU. | none | അളവ് രണ്ട് ഐ യു | [182543-api-114.wav](../../out/findings/F13/clips/182543-api-114.wav) |
| N-20 | mr-IN | मात्रा: 5 mg. | none | मात्रा पाच मिलिग्राम | [182543-api-115.wav](../../out/findings/F13/clips/182543-api-115.wav) |
| N-20 | mr-IN | मात्रा: 5 mcg. | none | मात्रा पाच एम सी एफ | [182543-api-116.wav](../../out/findings/F13/clips/182543-api-116.wav) |
| N-20 | mr-IN | मात्रा: 5 µg. | none | मात्रा पाच जी | [182543-api-117.wav](../../out/findings/F13/clips/182543-api-117.wav) |
| N-20 | mr-IN | मात्रा: 5 μg. | none | मात्र पाच मुजी | [182543-api-118.wav](../../out/findings/F13/clips/182543-api-118.wav) |
| N-20 | mr-IN | मात्रा: 120/80 mmHg. | none | मात्रा एकशे वीस बाय ऐंशी एम एम एन जी | [182543-api-119.wav](../../out/findings/F13/clips/182543-api-119.wav) |
| N-20 | mr-IN | मात्रा: 2 IU. | none | मात्रा दोन आय यू | [182543-api-120.wav](../../out/findings/F13/clips/182543-api-120.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 5 mg. | none | ਖੁਰਾਕ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ। | [182543-api-121.wav](../../out/findings/F13/clips/182543-api-121.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 5 mcg. | none | ਖੁਰਾਕ ਪੰਜ ਮੈਗਗੀ | [182543-api-122.wav](../../out/findings/F13/clips/182543-api-122.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 5 µg. | none | ਖੁਰਾਕ ਪੰਜ ਜੀ | [182543-api-123.wav](../../out/findings/F13/clips/182543-api-123.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 5 μg. | none | ਖੁਰਾਕ ਪੰਜ ਮਿਊ | [182543-api-124.wav](../../out/findings/F13/clips/182543-api-124.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 120/80 mmHg. | none | ਖੁਰਾਕ ਇੱਕ ਸੌ ਵੀਹ ਬਾਏ ਅੱਸੀ ਐਮ ਐਮ ਐਚ ਈ। | [182543-api-125.wav](../../out/findings/F13/clips/182543-api-125.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 2 IU. | none | ਖੁਰਾਕ, ਦੋ ਆਯੂ। | [182543-api-126.wav](../../out/findings/F13/clips/182543-api-126.wav) |
| N-22 | od-IN | ମାତ୍ରା: 5 mg. | none | ମାତ୍ରା ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ | [182543-api-127.wav](../../out/findings/F13/clips/182543-api-127.wav) |
| N-22 | od-IN | ମାତ୍ରା: 5 mcg. | none | ମାତ୍ରା ପାଞ୍ଚ ଏମ୍ ସି ଏ ଜେ | [182543-api-128.wav](../../out/findings/F13/clips/182543-api-128.wav) |
| N-22 | od-IN | ମାତ୍ରା: 5 µg. | none | ମାତ୍ରା ପାଞ୍ଚ ଜି | [182543-api-129.wav](../../out/findings/F13/clips/182543-api-129.wav) |
| N-22 | od-IN | ମାତ୍ରା: 5 μg. | none | ମାତ୍ରା ପାଞ୍ଚ ମୁଜି | [182543-api-130.wav](../../out/findings/F13/clips/182543-api-130.wav) |
| N-22 | od-IN | ମାତ୍ରା: 120/80 mmHg. | none | ମାତ୍ରା ଶହେ କୋଡ଼ିଏ ବାଇ ଅଶୀ ଏନ୍ ଜି | [182543-api-131.wav](../../out/findings/F13/clips/182543-api-131.wav) |
| N-22 | od-IN | ମାତ୍ରା: 2 IU. | none | ମାତ୍ରା ଦୁଇ ଆଇ ୟୁ | [182543-api-132.wav](../../out/findings/F13/clips/182543-api-132.wav) |
| N-45 | en-IN | Dose: 5 mg. | none | Dose five milligram | [183041-api-232.wav](../../out/findings/F13/clips/183041-api-232.wav) |
| N-45 | en-IN | Dose: 5 mcg. | none | Dose five M C G | [183041-api-233.wav](../../out/findings/F13/clips/183041-api-233.wav) |
| N-45 | en-IN | Dose: 5 µg. | none | Dose five G | [183041-api-234.wav](../../out/findings/F13/clips/183041-api-234.wav) |
| N-45 | en-IN | Dose: 5 μg. | none | Dose five mughi | [183041-api-235.wav](../../out/findings/F13/clips/183041-api-235.wav) |
| N-45 | en-IN | Dose: 120/80 mmHg. | none | Dose one hundred and twenty by eighty mm ng | [183041-api-236.wav](../../out/findings/F13/clips/183041-api-236.wav) |
| N-45 | en-IN | Dose: 2 IU. | none | Dose two I U. | [183041-api-237.wav](../../out/findings/F13/clips/183041-api-237.wav) |
| N-46 | hi-IN | खुराक: 5 mg. | none | खुराक पाँच मिलीग्राम। | [183041-api-238.wav](../../out/findings/F13/clips/183041-api-238.wav) |
| N-46 | hi-IN | खुराक: 5 mcg. | none | खुराक पाँच एम सी एन। | [183041-api-239.wav](../../out/findings/F13/clips/183041-api-239.wav) |
| N-46 | hi-IN | खुराक: 5 µg. | none | खुराक पाँच जी | [183041-api-240.wav](../../out/findings/F13/clips/183041-api-240.wav) |
| N-46 | hi-IN | खुराक: 5 μg. | none | खुराक पाँच म्यू जी | [183041-api-241.wav](../../out/findings/F13/clips/183041-api-241.wav) |
| N-46 | hi-IN | खुराक: 120/80 mmHg. | none | खुराक एक सौ बीस बाय अस्सी एम एम एच जी। | [183041-api-242.wav](../../out/findings/F13/clips/183041-api-242.wav) |
| N-46 | hi-IN | खुराक: 2 IU. | none | खुराक दो आई ओ। | [183041-api-243.wav](../../out/findings/F13/clips/183041-api-243.wav) |
| N-47 | bn-IN | মাত্রা: 5 mg. | none | মাত্রা পাঁচ মিলিগ্রাম। | [183041-api-244.wav](../../out/findings/F13/clips/183041-api-244.wav) |
| N-47 | bn-IN | মাত্রা: 5 mcg. | none | মাত্রা পাঁচ এম সি এফ। | [183041-api-245.wav](../../out/findings/F13/clips/183041-api-245.wav) |
| N-47 | bn-IN | মাত্রা: 5 µg. | none | মাত্রা পাঁচ জি | [183041-api-246.wav](../../out/findings/F13/clips/183041-api-246.wav) |
| N-47 | bn-IN | মাত্রা: 5 μg. | none | মাত্রা পাঁচ মিউজি। | [183041-api-247.wav](../../out/findings/F13/clips/183041-api-247.wav) |
| N-47 | bn-IN | মাত্রা: 120/80 mmHg. | none | মাত্রা একশো বিশ বাই আশি এম এন জি | [183041-api-248.wav](../../out/findings/F13/clips/183041-api-248.wav) |
| N-47 | bn-IN | মাত্রা: 2 IU. | none | মাত্রা দুই আই ইউ। | [183041-api-249.wav](../../out/findings/F13/clips/183041-api-249.wav) |
| N-48 | ta-IN | அளவு: 5 mg. | none | அளவு ஐந்து மில்லிகிராம் | [183041-api-250.wav](../../out/findings/F13/clips/183041-api-250.wav) |
| N-48 | ta-IN | அளவு: 5 mcg. | none | அளவு ஐந்து மெக்பிக்சல் | [183041-api-251.wav](../../out/findings/F13/clips/183041-api-251.wav) |
| N-48 | ta-IN | அளவு: 5 µg. | none | அளவு ஐந்து ஜி | [183041-api-252.wav](../../out/findings/F13/clips/183041-api-252.wav) |
| N-48 | ta-IN | அளவு: 5 μg. | none | அளவு ஐந்து ம்கி | [183041-api-253.wav](../../out/findings/F13/clips/183041-api-253.wav) |
| N-48 | ta-IN | அளவு: 120/80 mmHg. | none | அளவு நூற்று இருபது பை எண்பது எம் இது என்சி | [183041-api-254.wav](../../out/findings/F13/clips/183041-api-254.wav) |
| N-48 | ta-IN | அளவு: 2 IU. | none | அளவு இரண்டு ஐ யூ | [183041-api-255.wav](../../out/findings/F13/clips/183041-api-255.wav) |
| N-49 | te-IN | మోతాదు: 5 mg. | none | మోతాదు ఐదు మిల్లీగ్రామ్ | [183041-api-256.wav](../../out/findings/F13/clips/183041-api-256.wav) |
| N-49 | te-IN | మోతాదు: 5 mcg. | none | మోతాదు ఐదు ఎంసిఎ. | [183041-api-257.wav](../../out/findings/F13/clips/183041-api-257.wav) |
| N-49 | te-IN | మోతాదు: 5 µg. | none | మోతాదు ఐదు జి | [183041-api-258.wav](../../out/findings/F13/clips/183041-api-258.wav) |
| N-49 | te-IN | మోతాదు: 5 μg. | none | మోతాదు ఐదు మ్యూ జీ | [183041-api-259.wav](../../out/findings/F13/clips/183041-api-259.wav) |
| N-49 | te-IN | మోతాదు: 120/80 mmHg. | none | మోతాదు నూట ఇరవై బై ఎనభై ఎన్ ఈచ్ | [183041-api-260.wav](../../out/findings/F13/clips/183041-api-260.wav) |
| N-49 | te-IN | మోతాదు: 2 IU. | none | మోతాదు రెండు ఐయు | [183041-api-261.wav](../../out/findings/F13/clips/183041-api-261.wav) |
| N-50 | gu-IN | માત્રા: 5 mg. | none | માત્રા પાંચ મિલિગ્રામ | [183041-api-262.wav](../../out/findings/F13/clips/183041-api-262.wav) |
| N-50 | gu-IN | માત્રા: 5 mcg. | none | માત્રા પાંચ એમ સી | [183041-api-263.wav](../../out/findings/F13/clips/183041-api-263.wav) |
| N-50 | gu-IN | માત્રા: 5 µg. | none | માત્રા પાંચ જી | [183041-api-264.wav](../../out/findings/F13/clips/183041-api-264.wav) |
| N-50 | gu-IN | માત્રા: 5 μg. | none | માત્રા પાંચ મ્યુ | [183041-api-265.wav](../../out/findings/F13/clips/183041-api-265.wav) |
| N-50 | gu-IN | માત્રા: 120/80 mmHg. | none | માત્રા એકસો વીસ બાય એંસી એમ એન ઇંચી | [183041-api-266.wav](../../out/findings/F13/clips/183041-api-266.wav) |
| N-50 | gu-IN | માત્રા: 2 IU. | none | માત્રા બે આઈ યુ | [183041-api-267.wav](../../out/findings/F13/clips/183041-api-267.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 mg. | none | ಪ್ರಮಾಣ ಐದು ಮಿಲಿಗ್ರಾಂ | [183041-api-268.wav](../../out/findings/F13/clips/183041-api-268.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 mcg. | none | ಪ್ರಮಾಣ ಐದು ಎಂ ಸಿ ಎಸ್ | [183041-api-269.wav](../../out/findings/F13/clips/183041-api-269.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 µg. | none | ಪ್ರಮಾಣ ಐದು ಜಿ | [183041-api-270.wav](../../out/findings/F13/clips/183041-api-270.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 μg. | none | ಪ್ರಮಾಣ ಐದು ಮೆಜಿ | [183041-api-271.wav](../../out/findings/F13/clips/183041-api-271.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 120/80 mmHg. | none | ಪ್ರಮಾಣ ನೂ ಬೈ ಎಂಬತ್ತು ಎಂ ಎ ಎಂ | [183041-api-272.wav](../../out/findings/F13/clips/183041-api-272.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 2 IU. | none | ಪ್ರಮಾಣ ಎರಡು ಐ ಯು | [183041-api-273.wav](../../out/findings/F13/clips/183041-api-273.wav) |
| N-52 | ml-IN | അളവ്: 5 mg. | none | അളവ് അഞ്ച് മില്ലിഗ്രാം | [183041-api-274.wav](../../out/findings/F13/clips/183041-api-274.wav) |
| N-52 | ml-IN | അളവ്: 5 mcg. | none | അളവ് അഞ്ച് എം സി | [183041-api-275.wav](../../out/findings/F13/clips/183041-api-275.wav) |
| N-52 | ml-IN | അളവ്: 5 µg. | none | അളവ് അഞ്ച് ജി | [183041-api-276.wav](../../out/findings/F13/clips/183041-api-276.wav) |
| N-52 | ml-IN | അളവ്: 5 μg. | none | അളവ് അഞ്ച് മിയൂ. | [183041-api-277.wav](../../out/findings/F13/clips/183041-api-277.wav) |
| N-52 | ml-IN | അളവ്: 120/80 mmHg. | none | അളവ് ഒരു നൂറ്റി ഇരുപത് ബൈ എൺപത് എം എം എൻ ജി | [183041-api-278.wav](../../out/findings/F13/clips/183041-api-278.wav) |
| N-52 | ml-IN | അളവ്: 2 IU. | none | അളവ് രണ്ട് ഐ യു | [183041-api-279.wav](../../out/findings/F13/clips/183041-api-279.wav) |
| N-53 | mr-IN | मात्रा: 5 mg. | none | मात्रा पाच मिलीग्राम | [183041-api-280.wav](../../out/findings/F13/clips/183041-api-280.wav) |
| N-53 | mr-IN | मात्रा: 5 mcg. | none | मात्र पाच मेगा झिफ | [183041-api-281.wav](../../out/findings/F13/clips/183041-api-281.wav) |
| N-53 | mr-IN | मात्रा: 5 µg. | none | मात्रा पाच जी | [183041-api-282.wav](../../out/findings/F13/clips/183041-api-282.wav) |
| N-53 | mr-IN | मात्रा: 5 μg. | none | मात्रा पाच मु जी | [183041-api-283.wav](../../out/findings/F13/clips/183041-api-283.wav) |
| N-53 | mr-IN | मात्रा: 120/80 mmHg. | none | मात्रा एकशे वीस बाय ऐंशी एम एन सी | [183041-api-284.wav](../../out/findings/F13/clips/183041-api-284.wav) |
| N-53 | mr-IN | मात्रा: 2 IU. | none | मात्रा दोन आयु | [183041-api-285.wav](../../out/findings/F13/clips/183041-api-285.wav) |
| N-54 | pa-IN | ਖੁਰਾਕ: 5 mg. | none | ਖੁਰਾਕ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ | [183041-api-286.wav](../../out/findings/F13/clips/183041-api-286.wav) |
| N-54 | pa-IN | ਖੁਰਾਕ: 5 mcg. | none | ਖੁਰਾਕ ਪੰਚ ਐਮ ਸੀ | [183041-api-287.wav](../../out/findings/F13/clips/183041-api-287.wav) |
| N-54 | pa-IN | ਖੁਰਾਕ: 5 µg. | none | ਖੁਰਾਕ, ਪੰਜ ਜੀ। | [183041-api-288.wav](../../out/findings/F13/clips/183041-api-288.wav) |
| N-54 | pa-IN | ਖੁਰਾਕ: 5 μg. | none | ਖੁਰਾਕ, ਪੰਜ, ਮਗ। | [183041-api-289.wav](../../out/findings/F13/clips/183041-api-289.wav) |
| N-54 | pa-IN | ਖੁਰਾਕ: 120/80 mmHg. | none | ਖੁਰਾਕ ਇੱਕ ਸੌ ਬੀ ਬਾਏ ਅੱਸੀ ਐਮ ਐਮ ਐਨ ਜੀ | [183041-api-290.wav](../../out/findings/F13/clips/183041-api-290.wav) |
| N-54 | pa-IN | ਖੁਰਾਕ: 2 IU. | none | ਖੁਰਾਕ ਦੋ ਆਈ ਯੂ। | [183041-api-291.wav](../../out/findings/F13/clips/183041-api-291.wav) |
| N-55 | od-IN | ମାତ୍ରା: 5 mg. | none | ମାତ୍ରା ପାଞ୍ଚ ମିଲିଗ୍ରାମ | [183041-api-292.wav](../../out/findings/F13/clips/183041-api-292.wav) |
| N-55 | od-IN | ମାତ୍ରା: 5 mcg. | none | ମାତ୍ରା ପାଞ୍ଚ ଏମ୍ ଜେ | [183041-api-293.wav](../../out/findings/F13/clips/183041-api-293.wav) |
| N-55 | od-IN | ମାତ୍ରା: 5 µg. | none | ମାତ୍ରା ପାଞ୍ଚ ଜ | [183041-api-294.wav](../../out/findings/F13/clips/183041-api-294.wav) |
| N-55 | od-IN | ମାତ୍ରା: 5 μg. | none | ମାତ୍ରା ପାଞ୍ଚ ମୋଘ | [183041-api-295.wav](../../out/findings/F13/clips/183041-api-295.wav) |
| N-55 | od-IN | ମାତ୍ରା: 120/80 mmHg. | none | ମାତ୍ରା ଶହେ କୋଡ଼ିଏ ବାଏ ଅଶୀ ଇଞ୍ଚ ଜି | [183041-api-296.wav](../../out/findings/F13/clips/183041-api-296.wav) |
| N-55 | od-IN | ମାତ୍ରା: 2 IU. | none | ମାତ୍ରା ଦୁଇ ଆଇ ୟୁ | [183041-api-297.wav](../../out/findings/F13/clips/183041-api-297.wav) |

## F14. The half in 1½ is not said

**Severity: Critical.** 1½ is said as 1 in all 11 languages, three transcription modes. In an earlier run a lone ½ was also missing.

Source runs: `skill-1798462841350-1` (2026-12-28-183041-api-live). Every request and reply: [F14/evidence.json](F14/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Dose: 1-0-1. | none | Dose one zero one | [183041-api-67.wav](../../out/findings/F14/clips/183041-api-67.wav) |
| N-12 | en-IN | Dose: 0-0-1. | none | Dose zero zero one | [183041-api-68.wav](../../out/findings/F14/clips/183041-api-68.wav) |
| N-12 | en-IN | Dose: 2-3. | none | Dose two three | [183041-api-69.wav](../../out/findings/F14/clips/183041-api-69.wav) |
| N-12 | en-IN | Dose: 24x7. | none | Dose two four x seven | [183041-api-70.wav](../../out/findings/F14/clips/183041-api-70.wav) |
| N-12 | en-IN | Dose: 10-12%. | none | Dose ten to twelve percent | [183041-api-71.wav](../../out/findings/F14/clips/183041-api-71.wav) |
| N-12 | en-IN | Dose: 1½. | none | Dose one point | [183041-api-72.wav](../../out/findings/F14/clips/183041-api-72.wav) |
| N-13 | hi-IN | खुराक: 1-0-1. | none | खुराक एक शून्य एक | [183041-api-73.wav](../../out/findings/F14/clips/183041-api-73.wav) |
| N-13 | hi-IN | खुराक: 0-0-1. | none | खुराक शून्य शून्य एक | [183041-api-74.wav](../../out/findings/F14/clips/183041-api-74.wav) |
| N-13 | hi-IN | खुराक: 2-3. | none | खुराक दो तीन। | [183041-api-75.wav](../../out/findings/F14/clips/183041-api-75.wav) |
| N-13 | hi-IN | खुराक: 24x7. | none | खुराक टू फोर एक्स सेवन | [183041-api-76.wav](../../out/findings/F14/clips/183041-api-76.wav) |
| N-13 | hi-IN | खुराक: 10-12%. | none | खुराक टेन टू ट्वेल्व परसेंट | [183041-api-77.wav](../../out/findings/F14/clips/183041-api-77.wav) |
| N-13 | hi-IN | खुराक: 1½. | none | खुराक एक | [183041-api-78.wav](../../out/findings/F14/clips/183041-api-78.wav) |
| N-14 | bn-IN | মাত্রা: 1-0-1. | none | মাত্রা এক শূন্য এক | [183041-api-79.wav](../../out/findings/F14/clips/183041-api-79.wav) |
| N-14 | bn-IN | মাত্রা: 0-0-1. | none | মাত্রা শূন্য শূন্য এক | [183041-api-80.wav](../../out/findings/F14/clips/183041-api-80.wav) |
| N-14 | bn-IN | মাত্রা: 2-3. | none | মাত্রা দুই তিন। | [183041-api-81.wav](../../out/findings/F14/clips/183041-api-81.wav) |
| N-14 | bn-IN | মাত্রা: 24x7. | none | মাত্রা টু ফোর এক্স সেভেন। | [183041-api-82.wav](../../out/findings/F14/clips/183041-api-82.wav) |
| N-14 | bn-IN | মাত্রা: 10-12%. | none | মাত্রা টেন টু টুয়েলভ পার্সেন্ট | [183041-api-83.wav](../../out/findings/F14/clips/183041-api-83.wav) |
| N-14 | bn-IN | মাত্রা: 1½. | none | মাত্রা ওয়ান | [183041-api-84.wav](../../out/findings/F14/clips/183041-api-84.wav) |
| N-15 | ta-IN | அளவு: 1-0-1. | none | அளவு ஒன்று பூஜ்ஜியம் ஒன்று | [183041-api-85.wav](../../out/findings/F14/clips/183041-api-85.wav) |
| N-15 | ta-IN | அளவு: 0-0-1. | none | அளவு பூஜ்ஜியம் பூஜ்ஜியம் ஒன்று | [183041-api-86.wav](../../out/findings/F14/clips/183041-api-86.wav) |
| N-15 | ta-IN | அளவு: 2-3. | none | அளவு இரண்டு மூன்று | [183041-api-87.wav](../../out/findings/F14/clips/183041-api-87.wav) |
| N-15 | ta-IN | அளவு: 24x7. | none | அளவு டூ ஃபோர் எக்ஸ் செவன் | [183041-api-88.wav](../../out/findings/F14/clips/183041-api-88.wav) |
| N-15 | ta-IN | அளவு: 10-12%. | none | அளவு டென் டு ட்வெல்வ் பெர்சன்ட் | [183041-api-89.wav](../../out/findings/F14/clips/183041-api-89.wav) |
| N-15 | ta-IN | அளவு: 1½. | none | அளவு ஒன்ட் | [183041-api-90.wav](../../out/findings/F14/clips/183041-api-90.wav) |
| N-16 | te-IN | మోతాదు: 1-0-1. | none | మోతాదు ఒకటి సున్నా ఒకటి | [183041-api-91.wav](../../out/findings/F14/clips/183041-api-91.wav) |
| N-16 | te-IN | మోతాదు: 0-0-1. | none | మోతాదు సున్నా సున్నా ఒకటి | [183041-api-92.wav](../../out/findings/F14/clips/183041-api-92.wav) |
| N-16 | te-IN | మోతాదు: 2-3. | none | మోతాదు రెండు మూడు | [183041-api-93.wav](../../out/findings/F14/clips/183041-api-93.wav) |
| N-16 | te-IN | మోతాదు: 24x7. | none | మోతాదు టూ ఫోర్ ఎక్స్ సెవెన్ | [183041-api-94.wav](../../out/findings/F14/clips/183041-api-94.wav) |
| N-16 | te-IN | మోతాదు: 10-12%. | none | మోతాదు టెన్ టు ట్వెల్వ్ పర్సెంట్ | [183041-api-95.wav](../../out/findings/F14/clips/183041-api-95.wav) |
| N-16 | te-IN | మోతాదు: 1½. | none | మోతాదు వన్ | [183041-api-96.wav](../../out/findings/F14/clips/183041-api-96.wav) |
| N-17 | gu-IN | માત્રા: 1-0-1. | none | માત્રા એક શૂન્ય એક | [183041-api-97.wav](../../out/findings/F14/clips/183041-api-97.wav) |
| N-17 | gu-IN | માત્રા: 0-0-1. | none | માત્રા શૂન્ય શૂન્ય એક | [183041-api-98.wav](../../out/findings/F14/clips/183041-api-98.wav) |
| N-17 | gu-IN | માત્રા: 2-3. | none | માત્રા બે ત્રણ | [183041-api-99.wav](../../out/findings/F14/clips/183041-api-99.wav) |
| N-17 | gu-IN | માત્રા: 24x7. | none | માatra ટુ ફોર એક્સ સેવન | [183041-api-100.wav](../../out/findings/F14/clips/183041-api-100.wav) |
| N-17 | gu-IN | માત્રા: 10-12%. | none | માત્રા ટેન ટુ ટ્વેલ્વ પરસેન્ટ | [183041-api-101.wav](../../out/findings/F14/clips/183041-api-101.wav) |
| N-17 | gu-IN | માત્રા: 1½. | none | માત્રા એક | [183041-api-102.wav](../../out/findings/F14/clips/183041-api-102.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 1-0-1. | none | ಪ್ರಮಾಣ ಒಂದು ಸೊನ್ನೆ ಒಂದು | [183041-api-103.wav](../../out/findings/F14/clips/183041-api-103.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 0-0-1. | none | ಪ್ರಮಾಣ ಸೊನ್ನೆ ಸೊನ್ನೆ ಒಂದು | [183041-api-104.wav](../../out/findings/F14/clips/183041-api-104.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 2-3. | none | ಪ್ರಮಾಣ ಎರಡು ಮೂರು | [183041-api-105.wav](../../out/findings/F14/clips/183041-api-105.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 24x7. | none | ಪ್ರಮಾಣ ಟು ಫೋರ್ ಎಕ್ಸ್ ಸೆವೆನ್ | [183041-api-106.wav](../../out/findings/F14/clips/183041-api-106.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 10-12%. | none | ಪ್ರಮಾಣ ಟೆನ್ ಟು ಟ್ವೆಲ್ವ್ ಪರ್ಸೆಂಟ್ | [183041-api-107.wav](../../out/findings/F14/clips/183041-api-107.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 1½. | none | ಪ್ರಮಾಣ ಒನ್ | [183041-api-108.wav](../../out/findings/F14/clips/183041-api-108.wav) |
| N-19 | ml-IN | അളവ്: 1-0-1. | none | അളവ് ഒന്ന് പൂജ്യം ഒന്ന് | [183041-api-109.wav](../../out/findings/F14/clips/183041-api-109.wav) |
| N-19 | ml-IN | അളവ്: 0-0-1. | none | അളവ് പൂജ്യം പൂജ്യം ഒന്ന് | [183041-api-110.wav](../../out/findings/F14/clips/183041-api-110.wav) |
| N-19 | ml-IN | അളവ്: 2-3. | none | അളവ് രണ്ട് മൂന്ന് | [183041-api-111.wav](../../out/findings/F14/clips/183041-api-111.wav) |
| N-19 | ml-IN | അളവ്: 24x7. | none | അളവ് ടു ഫോർ എക്സ് സെവൻ | [183041-api-112.wav](../../out/findings/F14/clips/183041-api-112.wav) |
| N-19 | ml-IN | അളവ്: 10-12%. | none | അളവ് ടെൻ ടു ട്വൽവ് പെർസെന്റ് | [183041-api-113.wav](../../out/findings/F14/clips/183041-api-113.wav) |
| N-19 | ml-IN | അളവ്: 1½. | none | അളവ് വൺ | [183041-api-114.wav](../../out/findings/F14/clips/183041-api-114.wav) |
| N-20 | mr-IN | मात्रा: 1-0-1. | none | मात्रा एक शून्य एक | [183041-api-115.wav](../../out/findings/F14/clips/183041-api-115.wav) |
| N-20 | mr-IN | मात्रा: 0-0-1. | none | मात्रा शून्य शून्य एक | [183041-api-116.wav](../../out/findings/F14/clips/183041-api-116.wav) |
| N-20 | mr-IN | मात्रा: 2-3. | none | मात्रा दोन तीन | [183041-api-117.wav](../../out/findings/F14/clips/183041-api-117.wav) |
| N-20 | mr-IN | मात्रा: 24x7. | none | मात्रा टू फोर एक्स सेवेन | [183041-api-118.wav](../../out/findings/F14/clips/183041-api-118.wav) |
| N-20 | mr-IN | मात्रा: 10-12%. | none | मात्रा टेन टू ट्वेल्व परसेंट | [183041-api-119.wav](../../out/findings/F14/clips/183041-api-119.wav) |
| N-20 | mr-IN | मात्रा: 1½. | none | मात्रा एक | [183041-api-120.wav](../../out/findings/F14/clips/183041-api-120.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 1-0-1. | none | ਖੁਰਾਕ ਇੱਕ ਸਿਫ਼ਰ ਇੱਕ | [183041-api-121.wav](../../out/findings/F14/clips/183041-api-121.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 0-0-1. | none | ਖੁਰਾਕ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਇੱਕ। | [183041-api-122.wav](../../out/findings/F14/clips/183041-api-122.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 2-3. | none | ਖੁਰਾਕ ਦੋ ਤਿੰਨ। | [183041-api-123.wav](../../out/findings/F14/clips/183041-api-123.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 24x7. | none | ਖੁਰਾਕ ਟੂ ਫੋਰ ਐਕਸ ਸੈਵਨ | [183041-api-124.wav](../../out/findings/F14/clips/183041-api-124.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 10-12%. | none | ਖੁਰਾਕ ਟੈਨ ਟੂ ਟਵੈਲਵ ਪਰਸੈਂਟ। | [183041-api-125.wav](../../out/findings/F14/clips/183041-api-125.wav) |
| N-21 | pa-IN | ਖੁਰਾਕ: 1½. | none | ਖੁਰਾਕ, ਵੰਕ। | [183041-api-126.wav](../../out/findings/F14/clips/183041-api-126.wav) |
| N-22 | od-IN | ମାତ୍ରା: 1-0-1. | none | ମାତ୍ରା ଏକ ଶୂନ୍ୟ ଏକ | [183041-api-127.wav](../../out/findings/F14/clips/183041-api-127.wav) |
| N-22 | od-IN | ମାତ୍ରା: 0-0-1. | none | ମାତ୍ରା ଶୂନ୍ୟ ଶୂନ୍ୟ ଏକ | [183041-api-128.wav](../../out/findings/F14/clips/183041-api-128.wav) |
| N-22 | od-IN | ମାତ୍ରା: 2-3. | none | ମାତ୍ରା ଦୁଇ ତିନି | [183041-api-129.wav](../../out/findings/F14/clips/183041-api-129.wav) |
| N-22 | od-IN | ମାତ୍ରା: 24x7. | none | ମାତ୍ରା ଟୁ ଫୋର୍ ଏକ୍ସ ସେଭେନ୍ | [183041-api-130.wav](../../out/findings/F14/clips/183041-api-130.wav) |
| N-22 | od-IN | ମାତ୍ରା: 10-12%. | none | ମାତ୍ରା ଟେନ୍ ଟୁ ଟ୍ୱେଲ୍ଭ ପରସେଣ୍ଟ | [183041-api-131.wav](../../out/findings/F14/clips/183041-api-131.wav) |
| N-22 | od-IN | ମାତ୍ରା: 1½. | none | ମାତ୍ରା | [183041-api-132.wav](../../out/findings/F14/clips/183041-api-132.wav) |

## F15. Kannada may lose the tens after a hundred (listen to confirm)

**Severity: Critical.** 150, 250, 120/80 and ₹3,650.75 are heard as 100, 200, 100/80 and 3600.75. These tens fuse with the hundred in Kannada speech, so the transcriber could be at fault. Extends F8.

Source runs: `skill-1798462566087-1` (2026-12-28-182543-api-live), `skill-1798462841350-1` (2026-12-28-183041-api-live). Every request and reply: [F15/evidence.json](F15/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-7 | kn-IN | ಸಂಖ್ಯೆ: <70. | none | ಸಂಖ್ಯೆ ಲೆಸ್ ದೆನ್ ಎಪ್ಪತ್ತು | [182543-api-37.wav](../../out/findings/F15/clips/182543-api-37.wav) |
| N-7 | kn-IN | ಸಂಖ್ಯೆ: >250. | none | ಸಂಖ್ಯೆ ಗ್ರೇಟರ್ ದ್ಯಾನ್ ಇನ್ನೂ | [182543-api-38.wav](../../out/findings/F15/clips/182543-api-38.wav) |
| N-7 | kn-IN | ಸಂಖ್ಯೆ: ≤5. | none | ಸಂಖ್ಯೆ ಲೆಸ್ ದೆನ್ ಆರ್ ಈಕ್ವಲ್ ಟು ಐದು | [182543-api-39.wav](../../out/findings/F15/clips/182543-api-39.wav) |
| N-7 | kn-IN | ಸಂಖ್ಯೆ: ≥18. | none | ಸಂಖ್ಯೆ ಗ್ರೇಟರ್ ದ್ಯಾನ್ ಆರ್ ಈಕ್ವಲ್ ಟು ಹದಿನೆಂಟು | [182543-api-40.wav](../../out/findings/F15/clips/182543-api-40.wav) |
| N-7 | kn-IN | ಸಂಖ್ಯೆ: ±2. | none | ಸಂಖ್ಯೆ ಪ್ಲಸ್ ಆರ್ ಮೈನಸ್ ಎರಡು | [182543-api-41.wav](../../out/findings/F15/clips/182543-api-41.wav) |
| N-7 | kn-IN | ಸಂಖ್ಯೆ: < 90 / > 140. | none | ಸಂಖ್ಯೆ ಲೆಸ್ ದೆನ್ ತೊಂಬತ್ತು ಬೈ ಗ್ರೇಟರ್ ದೆನ್ ನೂರ ನಲವತ್ತು | [182543-api-42.wav](../../out/findings/F15/clips/182543-api-42.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 mg. | none | ಪ್ರಮಾಣ ಐದು ಮಿಲಿಗ್ರಾಂ | [182543-api-103.wav](../../out/findings/F15/clips/182543-api-103.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 mcg. | none | ಪ್ರಮಾಣ ಐದು ಎಂ ಸಿ ಎಫ್ | [182543-api-104.wav](../../out/findings/F15/clips/182543-api-104.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 µg. | none | ಪ್ರಮಣ ಐದು ಜಿ | [182543-api-105.wav](../../out/findings/F15/clips/182543-api-105.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 5 μg. | none | ಪ್ರಮಾಣ ಐದು ಮೆಜಿ | [182543-api-106.wav](../../out/findings/F15/clips/182543-api-106.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 120/80 mmHg. | none | ಪ್ರಮಾಣ ನೂರು ಬೈ ಎಂಬತ್ತು ಎಂ ಎಂ ಎನ್ ಜಿ | [182543-api-107.wav](../../out/findings/F15/clips/182543-api-107.wav) |
| N-18 | kn-IN | ಪ್ರಮಾಣ: 2 IU. | none | ಪ್ರಮಾಣ ಎರಡು ಐ ಯು ಯು | [182543-api-108.wav](../../out/findings/F15/clips/182543-api-108.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: 150. | none | ಮತ್ತ ನೂ | [183041-api-37.wav](../../out/findings/F15/clips/183041-api-37.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: 250. | none | ಮೊತ್ತ ಇನ್ನೂ | [183041-api-38.wav](../../out/findings/F15/clips/183041-api-38.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: ₹50. | none | ಮೊತ್ತ ಐವತ್ತು ರುಪೀಸ್ | [183041-api-39.wav](../../out/findings/F15/clips/183041-api-39.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: 5,050. | none | ಮೊತ್ತ ಐದು ಸಾವಿರದ ಐವತ್ತು | [183041-api-40.wav](../../out/findings/F15/clips/183041-api-40.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: 1,50,000. | none | ಮೊತ್ತ ಒಂದು ಲಕ್ಷದ ಐವತ್ತು ಸಾವಿರದ | [183041-api-41.wav](../../out/findings/F15/clips/183041-api-41.wav) |
| N-7 | kn-IN | ಮೊತ್ತ: ₹3,650.75. | none | ಮೊತ್ತ ಮೂರು ಸಾವಿರದ ಆರುನೂರು ದಶಾಂಶ ಏಳು ಐದು ರುಪೀಸ್ | [183041-api-42.wav](../../out/findings/F15/clips/183041-api-42.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: <70. | none | ಸಂಖ್ಯೆ ಲೆಸ್ ದೆನ್ ಎಪ್ಪತ್ತು | [183041-api-202.wav](../../out/findings/F15/clips/183041-api-202.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: >250. | none | ಸಂಖ್ಯೆ ಗ್ರೇಟರ್ ದ್ಯಾನ್ ಇನ್ನೂ | [183041-api-203.wav](../../out/findings/F15/clips/183041-api-203.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: ≤5. | none | ಸಂಖ್ಯೆ ಲೆಸ್ ದ್ಯಾನ್ ಆರ್ ಈಕ್ವಲ್ ಟು ಐದು | [183041-api-204.wav](../../out/findings/F15/clips/183041-api-204.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: ≥18. | none | ಸಂಖ್ಯೆ ಗ್ರೇಟರ್ ದ್ಯಾನ್ ಆರ್ ಈಕ್ವಲ್ ಟು ಹದಿನೆಂಟು | [183041-api-205.wav](../../out/findings/F15/clips/183041-api-205.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: ±2. | none | ಸಂಖ್ಯೆ ಪ್ಲಸ್ ಆರ್ ಮೈನಸ್ ಎರಡು | [183041-api-206.wav](../../out/findings/F15/clips/183041-api-206.wav) |
| N-40 | kn-IN | ಸಂಖ್ಯೆ: < 90 / > 140. | none | ಸಂಖ್ಯೆ ಲೆಸ್ ದ್ಯಾನ್ ತೊಂಬತ್ತು ಬೈ ಗ್ರೇಟರ್ ದ್ಯಾನ್ ನೂರ ನಲವತ್ತು | [183041-api-207.wav](../../out/findings/F15/clips/183041-api-207.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 mg. | none | ಪ್ರಮಾಣ ಐದು ಮಿಲಿಗ್ರಾಂ | [183041-api-268.wav](../../out/findings/F15/clips/183041-api-268.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 mcg. | none | ಪ್ರಮಾಣ ಐದು ಎಂ ಸಿ ಎಸ್ | [183041-api-269.wav](../../out/findings/F15/clips/183041-api-269.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 µg. | none | ಪ್ರಮಾಣ ಐದು ಜಿ | [183041-api-270.wav](../../out/findings/F15/clips/183041-api-270.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 5 μg. | none | ಪ್ರಮಾಣ ಐದು ಮೆಜಿ | [183041-api-271.wav](../../out/findings/F15/clips/183041-api-271.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 120/80 mmHg. | none | ಪ್ರಮಾಣ ನೂ ಬೈ ಎಂಬತ್ತು ಎಂ ಎ ಎಂ | [183041-api-272.wav](../../out/findings/F15/clips/183041-api-272.wav) |
| N-51 | kn-IN | ಪ್ರಮಾಣ: 2 IU. | none | ಪ್ರಮಾಣ ಎರಡು ಐ ಯು | [183041-api-273.wav](../../out/findings/F15/clips/183041-api-273.wav) |

## F16. ½, ¼ and ¾ are silent

**Severity: Critical.** '½ tablet' is said as 'tablet', so half a tablet is heard as a tablet. ¼ and ¾ the same; 2½ ml loses the half. All 11 languages, two voices (Tamil: one voice), three transcription modes.

Source runs: `skill-1798466870115-1` (2026-12-28-193750-api-live), `skill-1798467304881-1` (2026-12-28-194504-api-live). Every request and reply: [F16/evidence.json](F16/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-23 | en-IN | Report: ½ tablet. | none | Report, tablet. | [193750-api-145.wav](../../out/findings/F16/clips/193750-api-145.wav) |
| N-23 | en-IN | Report: ¼ tablet. | none | Report tablet | [193750-api-146.wav](../../out/findings/F16/clips/193750-api-146.wav) |
| N-23 | en-IN | Report: ¾ tablet. | none | Report, tablet. | [193750-api-147.wav](../../out/findings/F16/clips/193750-api-147.wav) |
| N-23 | en-IN | Report: 2½ ml. | none | Report two ml | [193750-api-148.wav](../../out/findings/F16/clips/193750-api-148.wav) |
| N-23 | en-IN | Report: 10⁶ IU. | none | Report ten I U. | [193750-api-149.wav](../../out/findings/F16/clips/193750-api-149.wav) |
| N-23 | en-IN | Report: 1.73 m². | none | Report one point seven three M | [193750-api-150.wav](../../out/findings/F16/clips/193750-api-150.wav) |
| N-24 | hi-IN | रिपोर्ट: ½ tablet. | none | रिपोर्ट टैबलेट | [193750-api-157.wav](../../out/findings/F16/clips/193750-api-157.wav) |
| N-24 | hi-IN | रिपोर्ट: ¼ tablet. | none | रिपोर्ट टैबलेट | [193750-api-158.wav](../../out/findings/F16/clips/193750-api-158.wav) |
| N-24 | hi-IN | रिपोर्ट: ¾ tablet. | none | रिपोर्ट टैबलेट। | [193750-api-159.wav](../../out/findings/F16/clips/193750-api-159.wav) |
| N-24 | hi-IN | रिपोर्ट: 2½ ml. | none | रिपोर्ट डू एम एल | [193750-api-160.wav](../../out/findings/F16/clips/193750-api-160.wav) |
| N-24 | hi-IN | रिपोर्ट: 10⁶ IU. | none | रिपोर्ट दस आयून। | [193750-api-161.wav](../../out/findings/F16/clips/193750-api-161.wav) |
| N-24 | hi-IN | रिपोर्ट: 1.73 m². | none | रिपोर्ट एक पॉइंट सात तीन एम। | [193750-api-162.wav](../../out/findings/F16/clips/193750-api-162.wav) |
| N-25 | bn-IN | রিপোর্ট: ½ tablet. | none | রিপোর্ট ট্যাবলেট। | [193750-api-163.wav](../../out/findings/F16/clips/193750-api-163.wav) |
| N-25 | bn-IN | রিপোর্ট: ¼ tablet. | none | রিপোর্ট ট্যাবলেট | [193750-api-164.wav](../../out/findings/F16/clips/193750-api-164.wav) |
| N-25 | bn-IN | রিপোর্ট: ¾ tablet. | none | রিপোর্ট ট্যাবলেট | [193750-api-165.wav](../../out/findings/F16/clips/193750-api-165.wav) |
| N-25 | bn-IN | রিপোর্ট: 2½ ml. | none | রিপোর্ট দু এম এ লা | [193750-api-166.wav](../../out/findings/F16/clips/193750-api-166.wav) |
| N-25 | bn-IN | রিপোর্ট: 10⁶ IU. | none | রিপোর্ট টট আই ইউ। | [193750-api-167.wav](../../out/findings/F16/clips/193750-api-167.wav) |
| N-25 | bn-IN | রিপোর্ট: 1.73 m². | none | রিপোর্ট এক পয়েন্ট সাত তিন এম | [193750-api-168.wav](../../out/findings/F16/clips/193750-api-168.wav) |
| N-26 | ta-IN | அறிக்கை: ½ tablet. | none | அறிக்கை டேப்லெட் | [193750-api-175.wav](../../out/findings/F16/clips/193750-api-175.wav) |
| N-26 | ta-IN | அறிக்கை: ¼ tablet. | none | அறிக்கை டேப்லெட் | [193750-api-176.wav](../../out/findings/F16/clips/193750-api-176.wav) |
| N-26 | ta-IN | அறிக்கை: ¾ tablet. | none | அறிக்கை டேப்லெட் | [193750-api-177.wav](../../out/findings/F16/clips/193750-api-177.wav) |
| N-26 | ta-IN | அறிக்கை: 2½ ml. | none | அறிக்கை, டுயமில். | [193750-api-178.wav](../../out/findings/F16/clips/193750-api-178.wav) |
| N-26 | ta-IN | அறிக்கை: 10⁶ IU. | none | அறிக்கை தந்தையு | [193750-api-179.wav](../../out/findings/F16/clips/193750-api-179.wav) |
| N-26 | ta-IN | அறிக்கை: 1.73 m². | none | அறிக்கை ஒன்று பாயிண்ட் ஏழு மூன்று எம் | [193750-api-180.wav](../../out/findings/F16/clips/193750-api-180.wav) |
| N-27 | te-IN | నివేదిక: ½ tablet. | none | నివేదిక టాబ్లెట్ | [193750-api-181.wav](../../out/findings/F16/clips/193750-api-181.wav) |
| N-27 | te-IN | నివేదిక: ¼ tablet. | none | నివేదిక టాబ్లెట్ | [193750-api-182.wav](../../out/findings/F16/clips/193750-api-182.wav) |
| N-27 | te-IN | నివేదిక: ¾ tablet. | none | నివేదిక టాబ్లెట్ | [193750-api-183.wav](../../out/findings/F16/clips/193750-api-183.wav) |
| N-27 | te-IN | నివేదిక: 2½ ml. | none | నివేదిక రూ ఎం ఎల్ | [193750-api-184.wav](../../out/findings/F16/clips/193750-api-184.wav) |
| N-27 | te-IN | నివేదిక: 10⁶ IU. | none | నివేదిక పది ఐ యూ | [193750-api-185.wav](../../out/findings/F16/clips/193750-api-185.wav) |
| N-27 | te-IN | నివేదిక: 1.73 m². | none | నివేదిక ఒకటి పాయింట్ ఏడు మూడు ఎం | [193750-api-186.wav](../../out/findings/F16/clips/193750-api-186.wav) |
| N-28 | gu-IN | રિપોર્ટ: ½ tablet. | none | રિપોર્ટ ટેબ્લેટ | [193750-api-187.wav](../../out/findings/F16/clips/193750-api-187.wav) |
| N-28 | gu-IN | રિપોર્ટ: ¼ tablet. | none | રિપોર્ટ ટેબ્લેટ | [193750-api-188.wav](../../out/findings/F16/clips/193750-api-188.wav) |
| N-28 | gu-IN | રિપોર્ટ: ¾ tablet. | none | રિપોર્ટ ટેબ્લેટ | [193750-api-189.wav](../../out/findings/F16/clips/193750-api-189.wav) |
| N-28 | gu-IN | રિપોર્ટ: 2½ ml. | none | રિપોર્ટ ડુ એમ એલ | [193750-api-190.wav](../../out/findings/F16/clips/193750-api-190.wav) |
| N-28 | gu-IN | રિપોર્ટ: 10⁶ IU. | none | રિપોર્ટ દસ આઈ યુ | [193750-api-191.wav](../../out/findings/F16/clips/193750-api-191.wav) |
| N-28 | gu-IN | રિપોર્ટ: 1.73 m². | none | રિપોર્ટ એક પોઇન્ટ સાત ત્રણ એમ | [193750-api-192.wav](../../out/findings/F16/clips/193750-api-192.wav) |
| N-29 | kn-IN | ವರದಿ: ½ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [193750-api-199.wav](../../out/findings/F16/clips/193750-api-199.wav) |
| N-29 | kn-IN | ವರದಿ: ¼ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [193750-api-200.wav](../../out/findings/F16/clips/193750-api-200.wav) |
| N-29 | kn-IN | ವರದಿ: ¾ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [193750-api-201.wav](../../out/findings/F16/clips/193750-api-201.wav) |
| N-29 | kn-IN | ವರದಿ: 2½ ml. | none | ವರದಿ ರೂ ಎಂ ಎಲ್ | [193750-api-202.wav](../../out/findings/F16/clips/193750-api-202.wav) |
| N-29 | kn-IN | ವರದಿ: 10⁶ IU. | none | ವರದಿ ತಸ್ ಐಯು | [193750-api-203.wav](../../out/findings/F16/clips/193750-api-203.wav) |
| N-29 | kn-IN | ವರದಿ: 1.73 m². | none | ವರದಿ ಒಂದು ಪಾಯಿಂಟ್ ಏಳು ಮೂರು ಎಂ | [193750-api-204.wav](../../out/findings/F16/clips/193750-api-204.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: ½ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [193750-api-205.wav](../../out/findings/F16/clips/193750-api-205.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: ¼ tablet. | none | റിപ്പോർട്ട്, ടാബ്ലറ്റ്. | [193750-api-206.wav](../../out/findings/F16/clips/193750-api-206.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: ¾ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [193750-api-207.wav](../../out/findings/F16/clips/193750-api-207.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: 2½ ml. | none | റിപ്പോർട്ട് ഡു എം എൽ | [193750-api-208.wav](../../out/findings/F16/clips/193750-api-208.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: 10⁶ IU. | none | റിപ്പോർട്ട് അത് ഐ യു | [193750-api-209.wav](../../out/findings/F16/clips/193750-api-209.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: 1.73 m². | none | റിപ്പോർട്ട് ഒന്ന് പോയിന്റ് ഏഴ് മൂന്ന് എം | [193750-api-210.wav](../../out/findings/F16/clips/193750-api-210.wav) |
| N-31 | mr-IN | अहवाल: ½ tablet. | none | अहवाल टॅबलेट | [193750-api-217.wav](../../out/findings/F16/clips/193750-api-217.wav) |
| N-31 | mr-IN | अहवाल: ¼ tablet. | none | अहवाल टॅबलेट | [193750-api-218.wav](../../out/findings/F16/clips/193750-api-218.wav) |
| N-31 | mr-IN | अहवाल: ¾ tablet. | none | अहवाल टॅबलेट | [193750-api-219.wav](../../out/findings/F16/clips/193750-api-219.wav) |
| N-31 | mr-IN | अहवाल: 2½ ml. | none | अहवाल दोन एम एल | [193750-api-220.wav](../../out/findings/F16/clips/193750-api-220.wav) |
| N-31 | mr-IN | अहवाल: 10⁶ IU. | none | अहवाल दस आय यू | [193750-api-221.wav](../../out/findings/F16/clips/193750-api-221.wav) |
| N-31 | mr-IN | अहवाल: 1.73 m². | none | अहवाल एक पॉईंट सात तीन एम | [193750-api-222.wav](../../out/findings/F16/clips/193750-api-222.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: ½ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [193750-api-229.wav](../../out/findings/F16/clips/193750-api-229.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: ¼ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [193750-api-230.wav](../../out/findings/F16/clips/193750-api-230.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: ¾ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [193750-api-231.wav](../../out/findings/F16/clips/193750-api-231.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: 2½ ml. | none | ਰਿਪੋਰਟ ਦੋ ਐਮ ਐਲ। | [193750-api-232.wav](../../out/findings/F16/clips/193750-api-232.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: 10⁶ IU. | none | ਰਿਪੋਰਟ ਦਸ ਆਈ ਯੂ | [193750-api-233.wav](../../out/findings/F16/clips/193750-api-233.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: 1.73 m². | none | ਰਿਪੋਰਟ ਇੱਕ ਪੁਆਇੰਟ ਸੱਤ ਤਿੰਨ ਐਮ। | [193750-api-234.wav](../../out/findings/F16/clips/193750-api-234.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: ½ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [193750-api-241.wav](../../out/findings/F16/clips/193750-api-241.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: ¼ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [193750-api-242.wav](../../out/findings/F16/clips/193750-api-242.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: ¾ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [193750-api-243.wav](../../out/findings/F16/clips/193750-api-243.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: 2½ ml. | none | ରିପୋର୍ଟ ଡ୍ୟାଟ୍ ଏମ୍ ଏଲ୍ | [193750-api-244.wav](../../out/findings/F16/clips/193750-api-244.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: 10⁶ IU. | none | ରିପୋର୍ଟ ଦଶ ଆଇ ୟୁ | [193750-api-245.wav](../../out/findings/F16/clips/193750-api-245.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: 1.73 m². | none | ରିପୋର୍ଟ ଏକ ପଏଣ୍ଟ ସାତ ତିନି ଏମ୍ | [193750-api-246.wav](../../out/findings/F16/clips/193750-api-246.wav) |
| N-45 | en-IN | Report: ½ tablet. | none | Report tablet | [194504-api-265.wav](../../out/findings/F16/clips/194504-api-265.wav) |
| N-45 | en-IN | Report: ¼ tablet. | none | Report tablet | [194504-api-266.wav](../../out/findings/F16/clips/194504-api-266.wav) |
| N-45 | en-IN | Report: ¾ tablet. | none | Report, tablet. | [194504-api-267.wav](../../out/findings/F16/clips/194504-api-267.wav) |
| N-45 | en-IN | Report: 2½ ml. | none | Report two ml | [194504-api-268.wav](../../out/findings/F16/clips/194504-api-268.wav) |
| N-45 | en-IN | Report: 10⁶ IU. | none | Report tense I you. | [194504-api-269.wav](../../out/findings/F16/clips/194504-api-269.wav) |
| N-45 | en-IN | Report: 1.73 m². | none | Report one point seven three M | [194504-api-270.wav](../../out/findings/F16/clips/194504-api-270.wav) |
| N-46 | hi-IN | रिपोर्ट: ½ tablet. | none | रिपोर्ट टैबलेट | [194504-api-277.wav](../../out/findings/F16/clips/194504-api-277.wav) |
| N-46 | hi-IN | रिपोर्ट: ¼ tablet. | none | रिपोर्ट टैबलेट | [194504-api-278.wav](../../out/findings/F16/clips/194504-api-278.wav) |
| N-46 | hi-IN | रिपोर्ट: ¾ tablet. | none | रिपोर्ट टैबलेट | [194504-api-279.wav](../../out/findings/F16/clips/194504-api-279.wav) |
| N-46 | hi-IN | रिपोर्ट: 2½ ml. | none | रिपोर्ट दो एम एल। | [194504-api-280.wav](../../out/findings/F16/clips/194504-api-280.wav) |
| N-46 | hi-IN | रिपोर्ट: 10⁶ IU. | none | रिपोर्ट दस आई यू। | [194504-api-281.wav](../../out/findings/F16/clips/194504-api-281.wav) |
| N-46 | hi-IN | रिपोर्ट: 1.73 m². | none | रिपोर्ट एक पॉइंट सात तीन एम। | [194504-api-282.wav](../../out/findings/F16/clips/194504-api-282.wav) |
| N-47 | bn-IN | রিপোর্ট: ½ tablet. | none | রিপোর্ট ট্যাবলেট | [194504-api-289.wav](../../out/findings/F16/clips/194504-api-289.wav) |
| N-47 | bn-IN | রিপোর্ট: ¼ tablet. | none | রিপোর্ট ট্যাবলেট | [194504-api-290.wav](../../out/findings/F16/clips/194504-api-290.wav) |
| N-47 | bn-IN | রিপোর্ট: ¾ tablet. | none | রিপোর্ট ট্যাবলেট | [194504-api-291.wav](../../out/findings/F16/clips/194504-api-291.wav) |
| N-47 | bn-IN | রিপোর্ট: 2½ ml. | none | রিপোর্ট দিদি এম এল | [194504-api-292.wav](../../out/findings/F16/clips/194504-api-292.wav) |
| N-47 | bn-IN | রিপোর্ট: 10⁶ IU. | none | রিপোর্ট দশ আই ইউ। | [194504-api-293.wav](../../out/findings/F16/clips/194504-api-293.wav) |
| N-47 | bn-IN | রিপোর্ট: 1.73 m². | none | রিপোর্ট এক পয়েন্ট সাত তিন এম | [194504-api-294.wav](../../out/findings/F16/clips/194504-api-294.wav) |
| N-48 | ta-IN | அறிக்கை: ½ tablet. | none | அறிக்கை டேப்லெட் | [194504-api-301.wav](../../out/findings/F16/clips/194504-api-301.wav) |
| N-48 | ta-IN | அறிக்கை: ¼ tablet. | none | அறிக்கை டேப்லெட் | [194504-api-302.wav](../../out/findings/F16/clips/194504-api-302.wav) |
| N-48 | ta-IN | அறிக்கை: ¾ tablet. | none | அறிக்கை டேப்லெட் | [194504-api-303.wav](../../out/findings/F16/clips/194504-api-303.wav) |
| N-48 | ta-IN | அறிக்கை: 2½ ml. | none | அறிக்கை டு மில் ஏ. | [194504-api-304.wav](../../out/findings/F16/clips/194504-api-304.wav) |
| N-48 | ta-IN | அறிக்கை: 10⁶ IU. | none | அறிக்கை தன் ஆயு. | [194504-api-305.wav](../../out/findings/F16/clips/194504-api-305.wav) |
| N-48 | ta-IN | அறிக்கை: 1.73 m². | none | அறிக்கை ஒன்று பாயிண்ட் ஏழு மூன்று எம் | [194504-api-306.wav](../../out/findings/F16/clips/194504-api-306.wav) |
| N-49 | te-IN | నివేదిక: ½ tablet. | none | నివేదిక టాబ్లెట్ | [194504-api-307.wav](../../out/findings/F16/clips/194504-api-307.wav) |
| N-49 | te-IN | నివేదిక: ¼ tablet. | none | నివేదిక టాబ్లెట్ | [194504-api-308.wav](../../out/findings/F16/clips/194504-api-308.wav) |
| N-49 | te-IN | నివేదిక: ¾ tablet. | none | నివేదిక టాబ్లెట్ | [194504-api-309.wav](../../out/findings/F16/clips/194504-api-309.wav) |
| N-49 | te-IN | నివేదిక: 2½ ml. | none | నివేదిక రూ ఎం ఎల్ | [194504-api-310.wav](../../out/findings/F16/clips/194504-api-310.wav) |
| N-49 | te-IN | నివేదిక: 10⁶ IU. | none | నివేదిక తెలియు | [194504-api-311.wav](../../out/findings/F16/clips/194504-api-311.wav) |
| N-49 | te-IN | నివేదిక: 1.73 m². | none | నివేదిక ఒకటి పాయింట్ ఏడు మూడు ఎం | [194504-api-312.wav](../../out/findings/F16/clips/194504-api-312.wav) |
| N-50 | gu-IN | રિપોર્ટ: ½ tablet. | none | રિપોર્ટ ટેબ્લેટ | [194504-api-313.wav](../../out/findings/F16/clips/194504-api-313.wav) |
| N-50 | gu-IN | રિપોર્ટ: ¼ tablet. | none | રિપોર્ટ ટેબ્લેટ | [194504-api-314.wav](../../out/findings/F16/clips/194504-api-314.wav) |
| N-50 | gu-IN | રિપોર્ટ: ¾ tablet. | none | રિપોર્ટ ટેબ્લેટ | [194504-api-315.wav](../../out/findings/F16/clips/194504-api-315.wav) |
| N-50 | gu-IN | રિપોર્ટ: 2½ ml. | none | રિપોર્ટ દો એમ એલ | [194504-api-316.wav](../../out/findings/F16/clips/194504-api-316.wav) |
| N-50 | gu-IN | રિપોર્ટ: 10⁶ IU. | none | રિપોર્ટ દસ આઈ યુ | [194504-api-317.wav](../../out/findings/F16/clips/194504-api-317.wav) |
| N-50 | gu-IN | રિપોર્ટ: 1.73 m². | none | રિપોર્ટ એક પોઇન્ટ સાત ત્રણ એમ | [194504-api-318.wav](../../out/findings/F16/clips/194504-api-318.wav) |
| N-51 | kn-IN | ವರದಿ: ½ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [194504-api-325.wav](../../out/findings/F16/clips/194504-api-325.wav) |
| N-51 | kn-IN | ವರದಿ: ¼ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [194504-api-326.wav](../../out/findings/F16/clips/194504-api-326.wav) |
| N-51 | kn-IN | ವರದಿ: ¾ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [194504-api-327.wav](../../out/findings/F16/clips/194504-api-327.wav) |
| N-51 | kn-IN | ವರದಿ: 2½ ml. | none | ವರದಿ, ಎರಡು ಎಂ ಎಲ್. | [194504-api-328.wav](../../out/findings/F16/clips/194504-api-328.wav) |
| N-51 | kn-IN | ವರದಿ: 10⁶ IU. | none | ವರದಿ ದತ್ ಐ ಯು | [194504-api-329.wav](../../out/findings/F16/clips/194504-api-329.wav) |
| N-51 | kn-IN | ವರದಿ: 1.73 m². | none | ವರದಿ ಒಂದು ಪಾಯಿಂಟ್ ಏಳು ಮೂರು ಎಂ | [194504-api-330.wav](../../out/findings/F16/clips/194504-api-330.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: ½ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [194504-api-331.wav](../../out/findings/F16/clips/194504-api-331.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: ¼ tablet. | none | റിപ്പോർട്ട് ടാബ്ലറ്റ് | [194504-api-332.wav](../../out/findings/F16/clips/194504-api-332.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: ¾ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [194504-api-333.wav](../../out/findings/F16/clips/194504-api-333.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: 2½ ml. | none | റിപ്പോർട്ട് ഡോഗൻ | [194504-api-334.wav](../../out/findings/F16/clips/194504-api-334.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: 10⁶ IU. | none | റിപ്പോർട്ട് ടസ് ഐ യു | [194504-api-335.wav](../../out/findings/F16/clips/194504-api-335.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: 1.73 m². | none | റിപ്പോർട്ട് ഒന്ന് പോയിൻറ്റ് ഏഴ് മൂന്ന് എം | [194504-api-336.wav](../../out/findings/F16/clips/194504-api-336.wav) |
| N-53 | mr-IN | अहवाल: ½ tablet. | none | अहवाल, टॅबलेट. | [194504-api-337.wav](../../out/findings/F16/clips/194504-api-337.wav) |
| N-53 | mr-IN | अहवाल: ¼ tablet. | none | अहवाल, टॅबलेट. | [194504-api-338.wav](../../out/findings/F16/clips/194504-api-338.wav) |
| N-53 | mr-IN | अहवाल: ¾ tablet. | none | अहवाल, टैबलेट. | [194504-api-339.wav](../../out/findings/F16/clips/194504-api-339.wav) |
| N-53 | mr-IN | अहवाल: 2½ ml. | none | अहवाल दोन एम एल | [194504-api-340.wav](../../out/findings/F16/clips/194504-api-340.wav) |
| N-53 | mr-IN | अहवाल: 10⁶ IU. | none | अहवाल दस आयु | [194504-api-341.wav](../../out/findings/F16/clips/194504-api-341.wav) |
| N-53 | mr-IN | अहवाल: 1.73 m². | none | अहवाल एक पॉईंट सात तीन एम | [194504-api-342.wav](../../out/findings/F16/clips/194504-api-342.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: ½ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [194504-api-349.wav](../../out/findings/F16/clips/194504-api-349.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: ¼ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [194504-api-350.wav](../../out/findings/F16/clips/194504-api-350.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: ¾ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [194504-api-351.wav](../../out/findings/F16/clips/194504-api-351.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: 2½ ml. | none | ਰਿਪੋਰਟ ਦੋ ਐਮ ਐਲ | [194504-api-352.wav](../../out/findings/F16/clips/194504-api-352.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: 10⁶ IU. | none | ਰਿਪੋਰਟ ਦਸ ਆਈ ਯੂ। | [194504-api-353.wav](../../out/findings/F16/clips/194504-api-353.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: 1.73 m². | none | ਰਿਪੋਰਟ ਇੱਕ ਪੁਆਇੰਟ ਸੱਤ ਤਿੰਨ ਐਮ | [194504-api-354.wav](../../out/findings/F16/clips/194504-api-354.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: ½ tablet. | none | ରିପୋର୍ଟ ଟ୍ୟାବଲେଟ୍ | [194504-api-361.wav](../../out/findings/F16/clips/194504-api-361.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: ¼ tablet. | none | ରିପୋର୍ଟ ଟ୍ୟାବଲେଟ୍ | [194504-api-362.wav](../../out/findings/F16/clips/194504-api-362.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: ¾ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [194504-api-363.wav](../../out/findings/F16/clips/194504-api-363.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: 2½ ml. | none | ରିପୋର୍ଟ ଦୁଇ ଏମ୍ ଏଲ୍ | [194504-api-364.wav](../../out/findings/F16/clips/194504-api-364.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: 10⁶ IU. | none | ରିପୋର୍ଟ ଦଶ ଆଇ ୟୁ | [194504-api-365.wav](../../out/findings/F16/clips/194504-api-365.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: 1.73 m². | none | ରିପୋର୍ଟ ଏକ ପଏଣ୍ଟ ସାତ ତିନି ଏମ୍ | [194504-api-366.wav](../../out/findings/F16/clips/194504-api-366.wav) |

## F17. A minus or negative mark in a result is dropped

**Severity: Critical.** 'O-' is said as 'O', 'AB−' as 'AB', 'Malaria (-)' as 'Malaria'. All 11 languages, two voices (Tamil: one voice). '-ve' is read as letters ('HIV V'). O+ keeps its plus.

Source runs: `skill-1798466870115-1` (2026-12-28-193750-api-live), `skill-1798467304881-1` (2026-12-28-194504-api-live). Every request and reply: [F17/evidence.json](F17/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | Report: O-. | none | Report O. | [193750-api-1.wav](../../out/findings/F17/clips/193750-api-1.wav) |
| N-1 | en-IN | Report: O+. | none | Report O plus | [193750-api-2.wav](../../out/findings/F17/clips/193750-api-2.wav) |
| N-1 | en-IN | Report: AB−. | none | Report A B | [193750-api-3.wav](../../out/findings/F17/clips/193750-api-3.wav) |
| N-1 | en-IN | Report: HIV -ve. | none | Report H I V V | [193750-api-4.wav](../../out/findings/F17/clips/193750-api-4.wav) |
| N-1 | en-IN | Report: HBsAg +ve. | none | Report H B S age plus v | [193750-api-5.wav](../../out/findings/F17/clips/193750-api-5.wav) |
| N-1 | en-IN | Report: Malaria (-). | none | Report, Malaria. | [193750-api-6.wav](../../out/findings/F17/clips/193750-api-6.wav) |
| N-2 | hi-IN | रिपोर्ट: O-. | none | रिपोर्ट ओ | [193750-api-13.wav](../../out/findings/F17/clips/193750-api-13.wav) |
| N-2 | hi-IN | रिपोर्ट: O+. | none | रिपोर्ट ओ प्लस। | [193750-api-14.wav](../../out/findings/F17/clips/193750-api-14.wav) |
| N-2 | hi-IN | रिपोर्ट: AB−. | none | रिपोर्ट ए बी | [193750-api-15.wav](../../out/findings/F17/clips/193750-api-15.wav) |
| N-2 | hi-IN | रिपोर्ट: HIV -ve. | none | रिपोर्ट एच आई वी ई वी | [193750-api-16.wav](../../out/findings/F17/clips/193750-api-16.wav) |
| N-2 | hi-IN | रिपोर्ट: HBsAg +ve. | none | रिपोर्ट एच बी एस ए जी प्लस वी | [193750-api-17.wav](../../out/findings/F17/clips/193750-api-17.wav) |
| N-2 | hi-IN | रिपोर्ट: Malaria (-). | none | रिपोर्ट मलेरिया। | [193750-api-18.wav](../../out/findings/F17/clips/193750-api-18.wav) |
| N-3 | bn-IN | রিপোর্ট: O-. | none | রিপোর্ট ও | [193750-api-19.wav](../../out/findings/F17/clips/193750-api-19.wav) |
| N-3 | bn-IN | রিপোর্ট: O+. | none | রিপোর্ট ও প্লাস | [193750-api-20.wav](../../out/findings/F17/clips/193750-api-20.wav) |
| N-3 | bn-IN | রিপোর্ট: AB−. | none | রিপোর্ট এ বি | [193750-api-21.wav](../../out/findings/F17/clips/193750-api-21.wav) |
| N-3 | bn-IN | রিপোর্ট: HIV -ve. | none | রিপোর্ট এইচ আই ভি ভি | [193750-api-22.wav](../../out/findings/F17/clips/193750-api-22.wav) |
| N-3 | bn-IN | রিপোর্ট: HBsAg +ve. | none | রিপোর্ট এইচ বি এস এ জি প্লাস ভি ই | [193750-api-23.wav](../../out/findings/F17/clips/193750-api-23.wav) |
| N-3 | bn-IN | রিপোর্ট: Malaria (-). | none | রিপোর্ট ম্যালেরিয়া। | [193750-api-24.wav](../../out/findings/F17/clips/193750-api-24.wav) |
| N-4 | ta-IN | அறிக்கை: O-. | none | அறிக்கை ஓ | [193750-api-25.wav](../../out/findings/F17/clips/193750-api-25.wav) |
| N-4 | ta-IN | அறிக்கை: O+. | none | அறிக்கை ஓ பிளஸ். | [193750-api-26.wav](../../out/findings/F17/clips/193750-api-26.wav) |
| N-4 | ta-IN | அறிக்கை: AB−. | none | அறிக்கை ஏ பி | [193750-api-27.wav](../../out/findings/F17/clips/193750-api-27.wav) |
| N-4 | ta-IN | அறிக்கை: HIV -ve. | none | அறிக்கை எச்ஐவி விஇ | [193750-api-28.wav](../../out/findings/F17/clips/193750-api-28.wav) |
| N-4 | ta-IN | அறிக்கை: HBsAg +ve. | none | அறிக்கை எச் பி எஸ் ஏ ஜி பிளஸ் வி | [193750-api-29.wav](../../out/findings/F17/clips/193750-api-29.wav) |
| N-4 | ta-IN | அறிக்கை: Malaria (-). | none | அறிக்கை, மலேரியா. | [193750-api-30.wav](../../out/findings/F17/clips/193750-api-30.wav) |
| N-5 | te-IN | నివేదిక: O-. | none | నివేదిక ఓ | [193750-api-31.wav](../../out/findings/F17/clips/193750-api-31.wav) |
| N-5 | te-IN | నివేదిక: O+. | none | నివేదిక ఓ ప్లస్ | [193750-api-32.wav](../../out/findings/F17/clips/193750-api-32.wav) |
| N-5 | te-IN | నివేదిక: AB−. | none | నివేదిక ఏ బి | [193750-api-33.wav](../../out/findings/F17/clips/193750-api-33.wav) |
| N-5 | te-IN | నివేదిక: HIV -ve. | none | నివేదిక హెచ్ఐవి వి | [193750-api-34.wav](../../out/findings/F17/clips/193750-api-34.wav) |
| N-5 | te-IN | నివేదిక: HBsAg +ve. | none | నివేదిక హెచ్ బి ఎస్ ఆగు ప్లస్ వి | [193750-api-35.wav](../../out/findings/F17/clips/193750-api-35.wav) |
| N-5 | te-IN | నివేదిక: Malaria (-). | none | నివేదిక మలేరియా | [193750-api-36.wav](../../out/findings/F17/clips/193750-api-36.wav) |
| N-6 | gu-IN | રિપોર્ટ: O-. | none | રિપોર્ટ ઓ | [193750-api-37.wav](../../out/findings/F17/clips/193750-api-37.wav) |
| N-6 | gu-IN | રિપોર્ટ: O+. | none | રિપોર્ટ ઓ પ્લસ | [193750-api-38.wav](../../out/findings/F17/clips/193750-api-38.wav) |
| N-6 | gu-IN | રિપોર્ટ: AB−. | none | રિપોર્ટ એ બી | [193750-api-39.wav](../../out/findings/F17/clips/193750-api-39.wav) |
| N-6 | gu-IN | રિપોર્ટ: HIV -ve. | none | રિપોર્ટ એચઆઇવી વી ઈ | [193750-api-40.wav](../../out/findings/F17/clips/193750-api-40.wav) |
| N-6 | gu-IN | રિપોર્ટ: HBsAg +ve. | none | રિપોર્ટ એચ બી એસ એ જી પ્લસ વી | [193750-api-41.wav](../../out/findings/F17/clips/193750-api-41.wav) |
| N-6 | gu-IN | રિપોર્ટ: Malaria (-). | none | રિપોર્ટ મલેરિયા | [193750-api-42.wav](../../out/findings/F17/clips/193750-api-42.wav) |
| N-7 | kn-IN | ವರದಿ: O-. | none | ವರದಿ ಓ | [193750-api-49.wav](../../out/findings/F17/clips/193750-api-49.wav) |
| N-7 | kn-IN | ವರದಿ: O+. | none | ವರದಿ ಓ ಪ್ಲಸ್ | [193750-api-50.wav](../../out/findings/F17/clips/193750-api-50.wav) |
| N-7 | kn-IN | ವರದಿ: AB−. | none | ವರದಿ ಎ ಬಿ | [193750-api-51.wav](../../out/findings/F17/clips/193750-api-51.wav) |
| N-7 | kn-IN | ವರದಿ: HIV -ve. | none | ವರದಿ ಎಚ್ ಐ ವಿ ವಿ | [193750-api-52.wav](../../out/findings/F17/clips/193750-api-52.wav) |
| N-7 | kn-IN | ವರದಿ: HBsAg +ve. | none | ವರದಿ ಎಚ್ ಬಿ ಎಸ್ ಅಗ್ ಪ್ಲಸ್ ವಿ | [193750-api-53.wav](../../out/findings/F17/clips/193750-api-53.wav) |
| N-7 | kn-IN | ವರದಿ: Malaria (-). | none | ವರದಿ ಮಲೇರಿಯಾ | [193750-api-54.wav](../../out/findings/F17/clips/193750-api-54.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: O-. | none | റിപ്പോർട്ട് ഓ | [193750-api-55.wav](../../out/findings/F17/clips/193750-api-55.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: O+. | none | റിപ്പോർട്ട് ഒ പ്ലസ് | [193750-api-56.wav](../../out/findings/F17/clips/193750-api-56.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: AB−. | none | റിപ്പോർട്ട് എ ബി | [193750-api-57.wav](../../out/findings/F17/clips/193750-api-57.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: HIV -ve. | none | റിപ്പോർട്ട് എച്ച് ഐ വി വി ഇ | [193750-api-58.wav](../../out/findings/F17/clips/193750-api-58.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: HBsAg +ve. | none | റിപ്പോർട്ട് എച്ച് ബി എസ് എ ജി പ്ലസ് ബി ഇ | [193750-api-59.wav](../../out/findings/F17/clips/193750-api-59.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: Malaria (-). | none | റിപ്പോർട്ട് മലേറിയ | [193750-api-60.wav](../../out/findings/F17/clips/193750-api-60.wav) |
| N-9 | mr-IN | अहवाल: O-. | none | अहवाल ओ | [193750-api-61.wav](../../out/findings/F17/clips/193750-api-61.wav) |
| N-9 | mr-IN | अहवाल: O+. | none | अहवाल ओ प्लस | [193750-api-62.wav](../../out/findings/F17/clips/193750-api-62.wav) |
| N-9 | mr-IN | अहवाल: AB−. | none | अहवाल ए बी | [193750-api-63.wav](../../out/findings/F17/clips/193750-api-63.wav) |
| N-9 | mr-IN | अहवाल: HIV -ve. | none | अहवाल एच आय व्ही वी | [193750-api-64.wav](../../out/findings/F17/clips/193750-api-64.wav) |
| N-9 | mr-IN | अहवाल: HBsAg +ve. | none | अहवाल एच बी एस ए जी प्लस व्ही | [193750-api-65.wav](../../out/findings/F17/clips/193750-api-65.wav) |
| N-9 | mr-IN | अहवाल: Malaria (-). | none | अहवाल मलेरिया | [193750-api-66.wav](../../out/findings/F17/clips/193750-api-66.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: O-. | none | ਰਿਪੋਰਟ ਓ | [193750-api-67.wav](../../out/findings/F17/clips/193750-api-67.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: O+. | none | ਰਿਪੋਰਟ ਓ ਪਲੱਸ | [193750-api-68.wav](../../out/findings/F17/clips/193750-api-68.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: AB−. | none | ਰਿਪੋਰਟ ਏ ਬੀ | [193750-api-69.wav](../../out/findings/F17/clips/193750-api-69.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: HIV -ve. | none | ਰਿਪੋਰਟ ਐਚ ਆਈ ਵੀ ਵੀ | [193750-api-70.wav](../../out/findings/F17/clips/193750-api-70.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: HBsAg +ve. | none | ਰਿਪੋਰਟ ਐਚ ਬੀ ਐਸ ਏਜ ਪਲੱਸ ਫੇ | [193750-api-71.wav](../../out/findings/F17/clips/193750-api-71.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: Malaria (-). | none | ਰਿਪੋਰਟ ਮਲੇਰੀਆ | [193750-api-72.wav](../../out/findings/F17/clips/193750-api-72.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: O-. | none | ରିପୋର୍ଟ ଓ | [193750-api-73.wav](../../out/findings/F17/clips/193750-api-73.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: O+. | none | ରିପୋର୍ଟ ଓ ପ୍ଲସ୍ | [193750-api-74.wav](../../out/findings/F17/clips/193750-api-74.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: AB−. | none | ରିପୋର୍ଟ ଏ ବି | [193750-api-75.wav](../../out/findings/F17/clips/193750-api-75.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: HIV -ve. | none | ରିପୋର୍ଟ ଏଚ୍ ଆଇ ଭି ଭି | [193750-api-76.wav](../../out/findings/F17/clips/193750-api-76.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: HBsAg +ve. | none | ରିପୋର୍ଟ ଏଚ୍ ବି ଏସ୍ ଏ ଜି ପ୍ଲସ୍ ଭି | [193750-api-77.wav](../../out/findings/F17/clips/193750-api-77.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: Malaria (-). | none | ରିପୋର୍ଟ ମ୍ୟାଲେରିଆ | [193750-api-78.wav](../../out/findings/F17/clips/193750-api-78.wav) |
| N-23 | en-IN | Report: O-. | none | Report O | [194504-api-133.wav](../../out/findings/F17/clips/194504-api-133.wav) |
| N-23 | en-IN | Report: O+. | none | Report O plus | [194504-api-134.wav](../../out/findings/F17/clips/194504-api-134.wav) |
| N-23 | en-IN | Report: AB−. | none | Report A B | [194504-api-135.wav](../../out/findings/F17/clips/194504-api-135.wav) |
| N-23 | en-IN | Report: HIV -ve. | none | Report H I V V | [194504-api-136.wav](../../out/findings/F17/clips/194504-api-136.wav) |
| N-23 | en-IN | Report: HBsAg +ve. | none | Report H B S A G plus V E | [194504-api-137.wav](../../out/findings/F17/clips/194504-api-137.wav) |
| N-23 | en-IN | Report: Malaria (-). | none | Report, malaria. | [194504-api-138.wav](../../out/findings/F17/clips/194504-api-138.wav) |
| N-24 | hi-IN | रिपोर्ट: O-. | none | रिपोर्ट ओ | [194504-api-139.wav](../../out/findings/F17/clips/194504-api-139.wav) |
| N-24 | hi-IN | रिपोर्ट: O+. | none | रिपोर्ट ओ प्लस। | [194504-api-140.wav](../../out/findings/F17/clips/194504-api-140.wav) |
| N-24 | hi-IN | रिपोर्ट: AB−. | none | रिपोर्ट ए बी। | [194504-api-141.wav](../../out/findings/F17/clips/194504-api-141.wav) |
| N-24 | hi-IN | रिपोर्ट: HIV -ve. | none | रिपोर्ट एचआईवी भी। | [194504-api-142.wav](../../out/findings/F17/clips/194504-api-142.wav) |
| N-24 | hi-IN | रिपोर्ट: HBsAg +ve. | none | रिपोर्ट एच बी एस ए जी प्लस वे | [194504-api-143.wav](../../out/findings/F17/clips/194504-api-143.wav) |
| N-24 | hi-IN | रिपोर्ट: Malaria (-). | none | रिपोर्ट मलेरिया। | [194504-api-144.wav](../../out/findings/F17/clips/194504-api-144.wav) |
| N-25 | bn-IN | রিপোর্ট: O-. | none | রিপোর্ট ও | [194504-api-145.wav](../../out/findings/F17/clips/194504-api-145.wav) |
| N-25 | bn-IN | রিপোর্ট: O+. | none | রিপোর্ট ও প্লাস | [194504-api-146.wav](../../out/findings/F17/clips/194504-api-146.wav) |
| N-25 | bn-IN | রিপোর্ট: AB−. | none | রিপোর্ট এ বি | [194504-api-147.wav](../../out/findings/F17/clips/194504-api-147.wav) |
| N-25 | bn-IN | রিপোর্ট: HIV -ve. | none | রিপোর্ট এইচ আই ভি ভি | [194504-api-148.wav](../../out/findings/F17/clips/194504-api-148.wav) |
| N-25 | bn-IN | রিপোর্ট: HBsAg +ve. | none | রিপোর্ট এইচ বি এস এ জি প্লাস ভি | [194504-api-149.wav](../../out/findings/F17/clips/194504-api-149.wav) |
| N-25 | bn-IN | রিপোর্ট: Malaria (-). | none | রিপোর্ট ম্যালেরিয়া | [194504-api-150.wav](../../out/findings/F17/clips/194504-api-150.wav) |
| N-26 | ta-IN | அறிக்கை: O-. | none | அறிக்கை ஓ | [194504-api-151.wav](../../out/findings/F17/clips/194504-api-151.wav) |
| N-26 | ta-IN | அறிக்கை: O+. | none | அறிக்கை. ஓ பிளஸ். | [194504-api-152.wav](../../out/findings/F17/clips/194504-api-152.wav) |
| N-26 | ta-IN | அறிக்கை: AB−. | none | அறிக்கை ஏபி | [194504-api-153.wav](../../out/findings/F17/clips/194504-api-153.wav) |
| N-26 | ta-IN | அறிக்கை: HIV -ve. | none | அறிக்கை எச்ஐவி வி இ | [194504-api-154.wav](../../out/findings/F17/clips/194504-api-154.wav) |
| N-26 | ta-IN | அறிக்கை: HBsAg +ve. | none | அறிக்கை எச் பி எஸ் ஏ ஜி பிளஸ் வி | [194504-api-155.wav](../../out/findings/F17/clips/194504-api-155.wav) |
| N-26 | ta-IN | அறிக்கை: Malaria (-). | none | அறிக்கை மலேரியா | [194504-api-156.wav](../../out/findings/F17/clips/194504-api-156.wav) |
| N-27 | te-IN | నివేదిక: O-. | none | నివేదిక ఓ | [194504-api-157.wav](../../out/findings/F17/clips/194504-api-157.wav) |
| N-27 | te-IN | నివేదిక: O+. | none | నివేదికా ఓ ప్లస్ | [194504-api-158.wav](../../out/findings/F17/clips/194504-api-158.wav) |
| N-27 | te-IN | నివేదిక: AB−. | none | నివేదిక ఏ బి | [194504-api-159.wav](../../out/findings/F17/clips/194504-api-159.wav) |
| N-27 | te-IN | నివేదిక: HIV -ve. | none | నివేదిక హెచ్ ఏ వి ఈ | [194504-api-160.wav](../../out/findings/F17/clips/194504-api-160.wav) |
| N-27 | te-IN | నివేదిక: HBsAg +ve. | none | నివేదిక హెచ్ బి ఎస్ ఏ జి ప్లస్ వి | [194504-api-161.wav](../../out/findings/F17/clips/194504-api-161.wav) |
| N-27 | te-IN | నివేదిక: Malaria (-). | none | నివేదిక మలేరియా | [194504-api-162.wav](../../out/findings/F17/clips/194504-api-162.wav) |
| N-28 | gu-IN | રિપોર્ટ: O-. | none | રિપોર્ટ ઓ | [194504-api-163.wav](../../out/findings/F17/clips/194504-api-163.wav) |
| N-28 | gu-IN | રિપોર્ટ: O+. | none | રિપોર્ટ ઓ પ્લસ | [194504-api-164.wav](../../out/findings/F17/clips/194504-api-164.wav) |
| N-28 | gu-IN | રિપોર્ટ: AB−. | none | રિપોર્ટ એબી | [194504-api-165.wav](../../out/findings/F17/clips/194504-api-165.wav) |
| N-28 | gu-IN | રિપોર્ટ: HIV -ve. | none | રિપોર્ટ એચ આઈ વી બી | [194504-api-166.wav](../../out/findings/F17/clips/194504-api-166.wav) |
| N-28 | gu-IN | રિપોર્ટ: HBsAg +ve. | none | રિપોર્ટ એચ બી એસ એજ પ્લસ વી | [194504-api-167.wav](../../out/findings/F17/clips/194504-api-167.wav) |
| N-28 | gu-IN | રિપોર્ટ: Malaria (-). | none | રિપોર્ટ મલેરિયા | [194504-api-168.wav](../../out/findings/F17/clips/194504-api-168.wav) |
| N-29 | kn-IN | ವರದಿ: O-. | none | ವರದಿ ಓ | [194504-api-169.wav](../../out/findings/F17/clips/194504-api-169.wav) |
| N-29 | kn-IN | ವರದಿ: O+. | none | ವರದಿ ಓ ಪ್ಲಸ್ | [194504-api-170.wav](../../out/findings/F17/clips/194504-api-170.wav) |
| N-29 | kn-IN | ವರದಿ: AB−. | none | ವರದಿ ಎ ಬಿ. | [194504-api-171.wav](../../out/findings/F17/clips/194504-api-171.wav) |
| N-29 | kn-IN | ವರದಿ: HIV -ve. | none | ವರದಿ ಎಚ್ಐವಿ ವಿ | [194504-api-172.wav](../../out/findings/F17/clips/194504-api-172.wav) |
| N-29 | kn-IN | ವರದಿ: HBsAg +ve. | none | ವರದಿ ಎಚ್ ಬಿ ಎಸ್ ಅಗ್ ಪ್ಲಸ್ ವಿ | [194504-api-173.wav](../../out/findings/F17/clips/194504-api-173.wav) |
| N-29 | kn-IN | ವರದಿ: Malaria (-). | none | ವರದಿ ಮಲೇರಿಯಾ | [194504-api-174.wav](../../out/findings/F17/clips/194504-api-174.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: O-. | none | റിപ്പോർട്ട് ഓ | [194504-api-175.wav](../../out/findings/F17/clips/194504-api-175.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: O+. | none | റിപ്പോർട്ട് ഒ പ്ലസ് | [194504-api-176.wav](../../out/findings/F17/clips/194504-api-176.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: AB−. | none | റിപ്പോർട്ട് എ ബി | [194504-api-177.wav](../../out/findings/F17/clips/194504-api-177.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: HIV -ve. | none | റിപ്പോർട്ട് എച്ച് ഐ വി വി ഇ | [194504-api-178.wav](../../out/findings/F17/clips/194504-api-178.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: HBsAg +ve. | none | റിപ്പോർട്ട് എച്ച് ബി എസ് എ ജി പ്ലസ് വി | [194504-api-179.wav](../../out/findings/F17/clips/194504-api-179.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: Malaria (-). | none | റിപ്പോർട്ട് മലേറിയ | [194504-api-180.wav](../../out/findings/F17/clips/194504-api-180.wav) |
| N-31 | mr-IN | अहवाल: O-. | none | अहवाल ओ | [194504-api-181.wav](../../out/findings/F17/clips/194504-api-181.wav) |
| N-31 | mr-IN | अहवाल: O+. | none | अहवाल ओ प्लस | [194504-api-182.wav](../../out/findings/F17/clips/194504-api-182.wav) |
| N-31 | mr-IN | अहवाल: AB−. | none | अहवाल ए बी | [194504-api-183.wav](../../out/findings/F17/clips/194504-api-183.wav) |
| N-31 | mr-IN | अहवाल: HIV -ve. | none | अहवाल एच आय व्ही वी | [194504-api-184.wav](../../out/findings/F17/clips/194504-api-184.wav) |
| N-31 | mr-IN | अहवाल: HBsAg +ve. | none | अहवाल एच बी एस एज प्लस व्ही | [194504-api-185.wav](../../out/findings/F17/clips/194504-api-185.wav) |
| N-31 | mr-IN | अहवाल: Malaria (-). | none | अहवाल, मलेरिया. | [194504-api-186.wav](../../out/findings/F17/clips/194504-api-186.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: O-. | none | ਰਿਪੋਰਟ ਓ | [194504-api-187.wav](../../out/findings/F17/clips/194504-api-187.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: O+. | none | ਰਿਪੋਰਟ ਓ ਪਲੱਸ | [194504-api-188.wav](../../out/findings/F17/clips/194504-api-188.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: AB−. | none | ਰਿਪੋਰਟ ਏ ਬੀ | [194504-api-189.wav](../../out/findings/F17/clips/194504-api-189.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: HIV -ve. | none | ਰਿਪੋਰਟ ਐਚ ਆਈ ਵੀ ਈ | [194504-api-190.wav](../../out/findings/F17/clips/194504-api-190.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: HBsAg +ve. | none | ਰਿਪੋਰਟ ਐਚ ਬੀ ਐਸ ਏਜ ਪਲੱਸ ਵੀ | [194504-api-191.wav](../../out/findings/F17/clips/194504-api-191.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: Malaria (-). | none | ਰਿਪੋਰਟ ਮਲੇਰੀਆ | [194504-api-192.wav](../../out/findings/F17/clips/194504-api-192.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: O-. | none | ରିପୋର୍ଟ ଓ | [194504-api-193.wav](../../out/findings/F17/clips/194504-api-193.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: O+. | none | ରିପୋର୍ଟ ଓ ପ୍ଲସ୍ | [194504-api-194.wav](../../out/findings/F17/clips/194504-api-194.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: AB−. | none | ରିପୋର୍ଟ ଏ ବି | [194504-api-195.wav](../../out/findings/F17/clips/194504-api-195.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: HIV -ve. | none | ରିପୋର୍ଟ ଏଚ୍ ଆଇ ଭି ଭି | [194504-api-196.wav](../../out/findings/F17/clips/194504-api-196.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: HBsAg +ve. | none | ରିପୋର୍ଟ ଏଚ୍ ବି ଏସ୍ ଆଗ୍ ପ୍ଲସ୍ ଭି | [194504-api-197.wav](../../out/findings/F17/clips/194504-api-197.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: Malaria (-). | none | ରିପୋର୍ଟ ମ୍ୟାଲେରିଆ | [194504-api-198.wav](../../out/findings/F17/clips/194504-api-198.wav) |

## F18. Up and down arrows are silent

**Severity: Critical.** 'BP ↓' is said as 'BP' and 'Sugar ↑' as 'Sugar', so the direction of the result is lost. All 11 languages, two voices (Tamil: one voice).

Source runs: `skill-1798466870115-1` (2026-12-28-193750-api-live), `skill-1798467304881-1` (2026-12-28-194504-api-live). Every request and reply: [F18/evidence.json](F18/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Report: BP ↓. | none | Report, B P. | [193750-api-79.wav](../../out/findings/F18/clips/193750-api-79.wav) |
| N-12 | en-IN | Report: Sugar ↑. | none | Report, Sugar. | [193750-api-80.wav](../../out/findings/F18/clips/193750-api-80.wav) |
| N-12 | en-IN | Report: K+ ↑↑. | none | Report K plus | [193750-api-81.wav](../../out/findings/F18/clips/193750-api-81.wav) |
| N-12 | en-IN | Report: BP 80/50 → 120/80. | none | Report B P eighty by fifty gives hundred and twenty by eighty. | [193750-api-82.wav](../../out/findings/F18/clips/193750-api-82.wav) |
| N-12 | en-IN | Report: 101.2°F. | none | Report one hundred and one point two degree Fahrenheit | [193750-api-83.wav](../../out/findings/F18/clips/193750-api-83.wav) |
| N-12 | en-IN | Report: SpO₂ 92%. | none | Report SPO ninety two percent | [193750-api-84.wav](../../out/findings/F18/clips/193750-api-84.wav) |
| N-13 | hi-IN | रिपोर्ट: BP ↓. | none | रिपोर्ट बीपी | [193750-api-85.wav](../../out/findings/F18/clips/193750-api-85.wav) |
| N-13 | hi-IN | रिपोर्ट: Sugar ↑. | none | रिपोर्ट शुगर। | [193750-api-86.wav](../../out/findings/F18/clips/193750-api-86.wav) |
| N-13 | hi-IN | रिपोर्ट: K+ ↑↑. | none | रिपोर्ट के प्लस | [193750-api-87.wav](../../out/findings/F18/clips/193750-api-87.wav) |
| N-13 | hi-IN | रिपोर्ट: BP 80/50 → 120/80. | none | रिपोर्ट बी पी अस्सी बाय पचास गिव्स एक सौ बीस बाय अस्सी। | [193750-api-88.wav](../../out/findings/F18/clips/193750-api-88.wav) |
| N-13 | hi-IN | रिपोर्ट: 101.2°F. | none | रिपोर्ट एक सौ एक दशमलव दो डिग्री फ़र्नाहीट। | [193750-api-89.wav](../../out/findings/F18/clips/193750-api-89.wav) |
| N-13 | hi-IN | रिपोर्ट: SpO₂ 92%. | none | रिपोर्ट एस पी ओ बानवे परसेंट। | [193750-api-90.wav](../../out/findings/F18/clips/193750-api-90.wav) |
| N-14 | bn-IN | রিপোর্ট: BP ↓. | none | রিপোর্ট বি পি | [193750-api-91.wav](../../out/findings/F18/clips/193750-api-91.wav) |
| N-14 | bn-IN | রিপোর্ট: Sugar ↑. | none | রিপোর্ট সুগার। | [193750-api-92.wav](../../out/findings/F18/clips/193750-api-92.wav) |
| N-14 | bn-IN | রিপোর্ট: K+ ↑↑. | none | রিপোর্ট কে প্লাস | [193750-api-93.wav](../../out/findings/F18/clips/193750-api-93.wav) |
| N-14 | bn-IN | রিপোর্ট: BP 80/50 → 120/80. | none | রিপোর্ট বি পি আশি বাই পঞ্চাশ গিভস একশো বিশ বাই আশি | [193750-api-94.wav](../../out/findings/F18/clips/193750-api-94.wav) |
| N-14 | bn-IN | রিপোর্ট: 101.2°F. | none | রিপোর্ট একশো এক দশমিক দুই ডিগ্রি ফারেনহাইট। | [193750-api-95.wav](../../out/findings/F18/clips/193750-api-95.wav) |
| N-14 | bn-IN | রিপোর্ট: SpO₂ 92%. | none | রিপোর্ট এস পি ও বিরানব্বই পার্সেন্ট। | [193750-api-96.wav](../../out/findings/F18/clips/193750-api-96.wav) |
| N-15 | ta-IN | அறிக்கை: BP ↓. | none | அறிக்கை பிபி | [193750-api-97.wav](../../out/findings/F18/clips/193750-api-97.wav) |
| N-15 | ta-IN | அறிக்கை: Sugar ↑. | none | அறிக்கை சுகர் | [193750-api-98.wav](../../out/findings/F18/clips/193750-api-98.wav) |
| N-15 | ta-IN | அறிக்கை: K+ ↑↑. | none | அறிக்கை கே பிளஸ் | [193750-api-99.wav](../../out/findings/F18/clips/193750-api-99.wav) |
| N-15 | ta-IN | அறிக்கை: BP 80/50 → 120/80. | none | அறிக்கை பி பி எண்பது பை ஐம்பது கிவ்ஸ் நூற்றி இருபது பை எண்பது | [193750-api-100.wav](../../out/findings/F18/clips/193750-api-100.wav) |
| N-15 | ta-IN | அறிக்கை: 101.2°F. | none | அறிக்கை நூற்று ஒன்று புள்ளி இரண்டு டிகிரி ஃபேர்னாஹைட் | [193750-api-101.wav](../../out/findings/F18/clips/193750-api-101.wav) |
| N-15 | ta-IN | அறிக்கை: SpO₂ 92%. | none | அறிக்கை எஸ்பிஓ தொண்ணூற்றி ரெண்டு பெர்சென்ட் | [193750-api-102.wav](../../out/findings/F18/clips/193750-api-102.wav) |
| N-16 | te-IN | నివేదిక: BP ↓. | none | నివేదికా బిపి | [193750-api-103.wav](../../out/findings/F18/clips/193750-api-103.wav) |
| N-16 | te-IN | నివేదిక: Sugar ↑. | none | నివేదిక షుగర్ | [193750-api-104.wav](../../out/findings/F18/clips/193750-api-104.wav) |
| N-16 | te-IN | నివేదిక: K+ ↑↑. | none | నివేదిక కే ప్లస్ | [193750-api-105.wav](../../out/findings/F18/clips/193750-api-105.wav) |
| N-16 | te-IN | నివేదిక: BP 80/50 → 120/80. | none | నివేదిక బీపీ ఎనభై బై యాభై గివ్స్ నూట ఇరవై బై ఎనభై | [193750-api-106.wav](../../out/findings/F18/clips/193750-api-106.wav) |
| N-16 | te-IN | నివేదిక: 101.2°F. | none | నివేదిక నూట ఒకటి దశాంశం రెండు డిగ్రీ ఫారన్ హైట్ | [193750-api-107.wav](../../out/findings/F18/clips/193750-api-107.wav) |
| N-16 | te-IN | నివేదిక: SpO₂ 92%. | none | నివేదిక ఎస్పీఓ తొంభై రెండు పర్సెంట్ | [193750-api-108.wav](../../out/findings/F18/clips/193750-api-108.wav) |
| N-17 | gu-IN | રિપોર્ટ: BP ↓. | none | રિપોર્ટ બી પી | [193750-api-109.wav](../../out/findings/F18/clips/193750-api-109.wav) |
| N-17 | gu-IN | રિપોર્ટ: Sugar ↑. | none | રિપોર્ટ શુગર | [193750-api-110.wav](../../out/findings/F18/clips/193750-api-110.wav) |
| N-17 | gu-IN | રિપોર્ટ: K+ ↑↑. | none | રિપોર્ટ કે પ્લસ | [193750-api-111.wav](../../out/findings/F18/clips/193750-api-111.wav) |
| N-17 | gu-IN | રિપોર્ટ: BP 80/50 → 120/80. | none | રિપોર્ટ બી પી એંસી બાય પચાસ ગિવ્સ એકસો વીસ બાય એંસી | [193750-api-112.wav](../../out/findings/F18/clips/193750-api-112.wav) |
| N-17 | gu-IN | રિપોર્ટ: 101.2°F. | none | રિપોર્ટ એકસો એક દશાંશ બે ડિગ્રી ફેરનહીટ | [193750-api-113.wav](../../out/findings/F18/clips/193750-api-113.wav) |
| N-17 | gu-IN | રિપોર્ટ: SpO₂ 92%. | none | રિપોર્ટ એસ પી ઓ બાણું પરસેન્ટ | [193750-api-114.wav](../../out/findings/F18/clips/193750-api-114.wav) |
| N-18 | kn-IN | ವರದಿ: BP ↓. | none | ವರದಿ ಬಿಪಿ | [193750-api-115.wav](../../out/findings/F18/clips/193750-api-115.wav) |
| N-18 | kn-IN | ವರದಿ: Sugar ↑. | none | ವರದಿ, ಶುಗರ್. | [193750-api-116.wav](../../out/findings/F18/clips/193750-api-116.wav) |
| N-18 | kn-IN | ವರದಿ: K+ ↑↑. | none | ವರದಿ ಕೆ ಪ್ಲಸ್ | [193750-api-117.wav](../../out/findings/F18/clips/193750-api-117.wav) |
| N-18 | kn-IN | ವರದಿ: BP 80/50 → 120/80. | none | ವರದಿ ಬಿ ಪಿ ಎಂಬತ್ತು ಬೈ ಐವತ್ತು ಗಿವ್ಸ್ ನೂ ಬೈ ಎಂಬತ್ತು | [193750-api-118.wav](../../out/findings/F18/clips/193750-api-118.wav) |
| N-18 | kn-IN | ವರದಿ: 101.2°F. | none | ವರದಿ ನೂರೊಂದು ದಶಾಂಶ ಎರಡು ಡಿಗ್ರಿ ಫರ್ನೈಟ್ | [193750-api-119.wav](../../out/findings/F18/clips/193750-api-119.wav) |
| N-18 | kn-IN | ವರದಿ: SpO₂ 92%. | none | ವರದಿ ಎಸ್ ಪಿ ಓ ತೊಂಬತ್ತೆರಡು ಪರ್ಸೆಂಟ್ | [193750-api-120.wav](../../out/findings/F18/clips/193750-api-120.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: BP ↓. | none | റിപ്പോർട്ട് ബി പി | [193750-api-121.wav](../../out/findings/F18/clips/193750-api-121.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: Sugar ↑. | none | റിപ്പോർട്ട് ഷുഗർ | [193750-api-122.wav](../../out/findings/F18/clips/193750-api-122.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: K+ ↑↑. | none | റിപ്പോർട്ട് ഹെ കെ പ്ലസ് | [193750-api-123.wav](../../out/findings/F18/clips/193750-api-123.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: BP 80/50 → 120/80. | none | റിപ്പോർട്ട് ബി പി എൺപത് ബൈ അമ്പത് ഗിവ്സ് ഒരു നൂറ്റി ഇരുപത് ബൈ എൺപത് | [193750-api-124.wav](../../out/findings/F18/clips/193750-api-124.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: 101.2°F. | none | റിപ്പോർട്ട് നൂറ്റി ഒന്ന് ദശാംശം രണ്ട് ഡിഗ്രി ഫർണഹീറ്റ് | [193750-api-125.wav](../../out/findings/F18/clips/193750-api-125.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: SpO₂ 92%. | none | റിപ്പോർട്ട് എസ് പി ഒ തൊണ്ണൂറ്റി രണ്ട് പെർസെന്റ് | [193750-api-126.wav](../../out/findings/F18/clips/193750-api-126.wav) |
| N-20 | mr-IN | अहवाल: BP ↓. | none | अहवाल बी पी | [193750-api-127.wav](../../out/findings/F18/clips/193750-api-127.wav) |
| N-20 | mr-IN | अहवाल: Sugar ↑. | none | अहवाल शुगर | [193750-api-128.wav](../../out/findings/F18/clips/193750-api-128.wav) |
| N-20 | mr-IN | अहवाल: K+ ↑↑. | none | अहवाल के प्लस | [193750-api-129.wav](../../out/findings/F18/clips/193750-api-129.wav) |
| N-20 | mr-IN | अहवाल: BP 80/50 → 120/80. | none | हवाल बी पी ऐंशी बाय पन्नास केव्ज एकशे वीस बाय ऐंशी | [193750-api-130.wav](../../out/findings/F18/clips/193750-api-130.wav) |
| N-20 | mr-IN | अहवाल: 101.2°F. | none | हवाल एकशे एक दशांश दोन डिग्री फेरनहाइट | [193750-api-131.wav](../../out/findings/F18/clips/193750-api-131.wav) |
| N-20 | mr-IN | अहवाल: SpO₂ 92%. | none | अहवाल एस पी ओ ब्याण्णव परसेंट | [193750-api-132.wav](../../out/findings/F18/clips/193750-api-132.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: BP ↓. | none | ਰਿਪੋਰਟ ਬੀਪੀ | [193750-api-133.wav](../../out/findings/F18/clips/193750-api-133.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: Sugar ↑. | none | ਰਿਪੋਰਟ ਸ਼ੂਗਰ | [193750-api-134.wav](../../out/findings/F18/clips/193750-api-134.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: K+ ↑↑. | none | ਰਿਪੋਰਟ ਕੇ ਪਲੱਸ | [193750-api-135.wav](../../out/findings/F18/clips/193750-api-135.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: BP 80/50 → 120/80. | none | ਰਿਪੋਰਟ ਬੀ ਪੀ ਐਸ ਸੀ ਬਾਈ ਪੰਜਾਹ ਗਿਵਜ਼ ਇੱਕ ਸੌ ਵੀਹ ਬਾਈ ਅੱਸੀ। | [193750-api-136.wav](../../out/findings/F18/clips/193750-api-136.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: 101.2°F. | none | ਰਿਪੋਰਟ ਇੱਕ ਸੌ ਇੱਕ ਦਸ਼ਮਲਵ ਦੋ ਡਿਗਰੀ ਫੈਰਨਾਈਟ। | [193750-api-137.wav](../../out/findings/F18/clips/193750-api-137.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: SpO₂ 92%. | none | ਰਿਪੋਰਟ ਐਸ ਪੀ ਓ ਬਾਨਵੇਂ ਪਰਸੈਂਟ। | [193750-api-138.wav](../../out/findings/F18/clips/193750-api-138.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: BP ↓. | none | ରିପୋର୍ଟ ବିପି | [193750-api-139.wav](../../out/findings/F18/clips/193750-api-139.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: Sugar ↑. | none | ରିପୋର୍ଟ ସୁଗାର୍ | [193750-api-140.wav](../../out/findings/F18/clips/193750-api-140.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: K+ ↑↑. | none | ରିପୋର୍ଟ କେ ପ୍ଲସ୍ | [193750-api-141.wav](../../out/findings/F18/clips/193750-api-141.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: BP 80/50 → 120/80. | none | ରିପୋର୍ଟ ବି ପି ଓଶି ବାଇ ପଚାଶ ଗିଭ୍ସ ଶହେ କୋଡ଼ିଏ ବାଇ ଓଶି | [193750-api-142.wav](../../out/findings/F18/clips/193750-api-142.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: 101.2°F. | none | ରିପୋର୍ଟ ଶହେ ଏକ ଦଶମିକ ଦୁଇ ଡିଗ୍ରୀ ଫାରେନହାଇଟ୍ | [193750-api-143.wav](../../out/findings/F18/clips/193750-api-143.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: SpO₂ 92%. | none | ରିପୋର୍ଟ ଏସ୍ ପି ଓ ବୟାନବେ ପର୍ସେଣ୍ଟ୍ | [193750-api-144.wav](../../out/findings/F18/clips/193750-api-144.wav) |
| N-34 | en-IN | Report: BP ↓. | none | Report B P | [194504-api-199.wav](../../out/findings/F18/clips/194504-api-199.wav) |
| N-34 | en-IN | Report: Sugar ↑. | none | Report, Sugar. | [194504-api-200.wav](../../out/findings/F18/clips/194504-api-200.wav) |
| N-34 | en-IN | Report: K+ ↑↑. | none | Report K plus | [194504-api-201.wav](../../out/findings/F18/clips/194504-api-201.wav) |
| N-34 | en-IN | Report: BP 80/50 → 120/80. | none | Report B P eighty by fifty gives one hundred and twenty by eighty | [194504-api-202.wav](../../out/findings/F18/clips/194504-api-202.wav) |
| N-34 | en-IN | Report: 101.2°F. | none | Report one hundred and one point two degree Fahrenheit | [194504-api-203.wav](../../out/findings/F18/clips/194504-api-203.wav) |
| N-34 | en-IN | Report: SpO₂ 92%. | none | Report S P O ninety two percent | [194504-api-204.wav](../../out/findings/F18/clips/194504-api-204.wav) |
| N-35 | hi-IN | रिपोर्ट: BP ↓. | none | रिपोर्ट बी पी | [194504-api-205.wav](../../out/findings/F18/clips/194504-api-205.wav) |
| N-35 | hi-IN | रिपोर्ट: Sugar ↑. | none | रिपोर्ट शुगर | [194504-api-206.wav](../../out/findings/F18/clips/194504-api-206.wav) |
| N-35 | hi-IN | रिपोर्ट: K+ ↑↑. | none | रिपोर्ट के प्लस | [194504-api-207.wav](../../out/findings/F18/clips/194504-api-207.wav) |
| N-35 | hi-IN | रिपोर्ट: BP 80/50 → 120/80. | none | रिपोर्ट बी पी अस्सी बाय पचास गिव्स एक सौ बीस बाय अस्सी। | [194504-api-208.wav](../../out/findings/F18/clips/194504-api-208.wav) |
| N-35 | hi-IN | रिपोर्ट: 101.2°F. | none | रिपोर्ट एक सौ एक दशमलव दो डिग्री फारेनहाइट। | [194504-api-209.wav](../../out/findings/F18/clips/194504-api-209.wav) |
| N-35 | hi-IN | रिपोर्ट: SpO₂ 92%. | none | रिपोर्ट एस पी ओ बानवे परसेंट। | [194504-api-210.wav](../../out/findings/F18/clips/194504-api-210.wav) |
| N-36 | bn-IN | রিপোর্ট: BP ↓. | none | রিপোর্ট বি পি। | [194504-api-211.wav](../../out/findings/F18/clips/194504-api-211.wav) |
| N-36 | bn-IN | রিপোর্ট: Sugar ↑. | none | রিপোর্ট, সুগার। | [194504-api-212.wav](../../out/findings/F18/clips/194504-api-212.wav) |
| N-36 | bn-IN | রিপোর্ট: K+ ↑↑. | none | রিপোর্ট কে প্লাস | [194504-api-213.wav](../../out/findings/F18/clips/194504-api-213.wav) |
| N-36 | bn-IN | রিপোর্ট: BP 80/50 → 120/80. | none | রিপোর্ট বি পি আশি বাই পঞ্চাশ গিভস একশো বিশ বাই আশি। | [194504-api-214.wav](../../out/findings/F18/clips/194504-api-214.wav) |
| N-36 | bn-IN | রিপোর্ট: 101.2°F. | none | রিপোর্ট একশো এক দশমিক দুই ডিগ্রি ফারেনহাইট। | [194504-api-215.wav](../../out/findings/F18/clips/194504-api-215.wav) |
| N-36 | bn-IN | রিপোর্ট: SpO₂ 92%. | none | রিপোর্ট এস পি ও বিরানব্বই পারসেন্ট। | [194504-api-216.wav](../../out/findings/F18/clips/194504-api-216.wav) |
| N-37 | ta-IN | அறிக்கை: BP ↓. | none | அறிக்கை பிபி | [194504-api-217.wav](../../out/findings/F18/clips/194504-api-217.wav) |
| N-37 | ta-IN | அறிக்கை: Sugar ↑. | none | அறிக்கை சுகர் | [194504-api-218.wav](../../out/findings/F18/clips/194504-api-218.wav) |
| N-37 | ta-IN | அறிக்கை: K+ ↑↑. | none | அறிக்கை கே பிளஸ் | [194504-api-219.wav](../../out/findings/F18/clips/194504-api-219.wav) |
| N-37 | ta-IN | அறிக்கை: BP 80/50 → 120/80. | none | அறிக்கை பி பி என்பது பை ஐம்பது கிவ்ஸ் நூற்றி இருபது பை எண்பது | [194504-api-220.wav](../../out/findings/F18/clips/194504-api-220.wav) |
| N-37 | ta-IN | அறிக்கை: 101.2°F. | none | அறிக்கை நூற்று ஒன்று புள்ளி இரண்டு டிகிரி ஃபேரன்ஹைட் | [194504-api-221.wav](../../out/findings/F18/clips/194504-api-221.wav) |
| N-37 | ta-IN | அறிக்கை: SpO₂ 92%. | none | அறிக்கை எஸ்பிஓ தொண்ணூற்றிரெண்டு பெர்சென்ட் | [194504-api-222.wav](../../out/findings/F18/clips/194504-api-222.wav) |
| N-38 | te-IN | నివేదిక: BP ↓. | none | నివేదిక బి పి | [194504-api-223.wav](../../out/findings/F18/clips/194504-api-223.wav) |
| N-38 | te-IN | నివేదిక: Sugar ↑. | none | నివేదిక షుగర్ | [194504-api-224.wav](../../out/findings/F18/clips/194504-api-224.wav) |
| N-38 | te-IN | నివేదిక: K+ ↑↑. | none | నివేదిక కే ప్లస్ | [194504-api-225.wav](../../out/findings/F18/clips/194504-api-225.wav) |
| N-38 | te-IN | నివేదిక: BP 80/50 → 120/80. | none | నివేదిక బీపీ ఎనభై బై యాభై గివ్స్ నూట ఇరవై బై ఎనభై | [194504-api-226.wav](../../out/findings/F18/clips/194504-api-226.wav) |
| N-38 | te-IN | నివేదిక: 101.2°F. | none | నివేదిక నూట ఒకటి దశాంశం రెండు డిగ్రీ ఫారెన్హీట్ | [194504-api-227.wav](../../out/findings/F18/clips/194504-api-227.wav) |
| N-38 | te-IN | నివేదిక: SpO₂ 92%. | none | నివేదిక ఎస్పీఓ తొంభై రెండు పర్సెంట్ | [194504-api-228.wav](../../out/findings/F18/clips/194504-api-228.wav) |
| N-39 | gu-IN | રિપોર્ટ: BP ↓. | none | રિપોર્ટ બી પી | [194504-api-229.wav](../../out/findings/F18/clips/194504-api-229.wav) |
| N-39 | gu-IN | રિપોર્ટ: Sugar ↑. | none | રિપોર્ટ શુગર | [194504-api-230.wav](../../out/findings/F18/clips/194504-api-230.wav) |
| N-39 | gu-IN | રિપોર્ટ: K+ ↑↑. | none | રિપોર્ટ કે પ્લસ | [194504-api-231.wav](../../out/findings/F18/clips/194504-api-231.wav) |
| N-39 | gu-IN | રિપોર્ટ: BP 80/50 → 120/80. | none | રિપોર્ટ બી પી એંસી બાય પચાસ ગિવ્સ એક સો વીસ બાય એંસી | [194504-api-232.wav](../../out/findings/F18/clips/194504-api-232.wav) |
| N-39 | gu-IN | રિપોર્ટ: 101.2°F. | none | રિપોર્ટ એક સો એક દશાંશ બે ડિગ્રી ફેરનહાઈટ | [194504-api-233.wav](../../out/findings/F18/clips/194504-api-233.wav) |
| N-39 | gu-IN | રિપોર્ટ: SpO₂ 92%. | none | રિપોર્ટ એસ પી ઓ બાણું પરસેન્ટ | [194504-api-234.wav](../../out/findings/F18/clips/194504-api-234.wav) |
| N-40 | kn-IN | ವರದಿ: BP ↓. | none | ವರದಿ ಬಿಪಿ | [194504-api-235.wav](../../out/findings/F18/clips/194504-api-235.wav) |
| N-40 | kn-IN | ವರದಿ: Sugar ↑. | none | ವರದಿ ಶುಗರ್ | [194504-api-236.wav](../../out/findings/F18/clips/194504-api-236.wav) |
| N-40 | kn-IN | ವರದಿ: K+ ↑↑. | none | ವರದಿ ಕೆ ಪ್ಲಸ್ | [194504-api-237.wav](../../out/findings/F18/clips/194504-api-237.wav) |
| N-40 | kn-IN | ವರದಿ: BP 80/50 → 120/80. | none | ವರದಿ ಬಿ ಪಿ ಎಂಬತ್ತು ಬೈ ಐವತ್ತು ಗಿವ್ಸ್ ನೂ ಬೈ ಎಂಬತ್ತು | [194504-api-238.wav](../../out/findings/F18/clips/194504-api-238.wav) |
| N-40 | kn-IN | ವರದಿ: 101.2°F. | none | ವರದಿ ನೂರೊಂದು ದಶಾಂಶ ಎರಡು ಡಿಗ್ರಿ ಫೇರನಹೈಟ್ | [194504-api-239.wav](../../out/findings/F18/clips/194504-api-239.wav) |
| N-40 | kn-IN | ವರದಿ: SpO₂ 92%. | none | ವರದಿ ಎಸ್ ಪಿ ಓ ತೊಂಬತ್ತೆರಡು ಪರ್ಸೆಂಟ್ | [194504-api-240.wav](../../out/findings/F18/clips/194504-api-240.wav) |
| N-41 | ml-IN | റിപ്പോർട്ട്: BP ↓. | none | റിപ്പോർട്ട് ബി പി | [194504-api-241.wav](../../out/findings/F18/clips/194504-api-241.wav) |
| N-41 | ml-IN | റിപ്പോർട്ട്: Sugar ↑. | none | റിപ്പോർട്ട് ഷുഗർ | [194504-api-242.wav](../../out/findings/F18/clips/194504-api-242.wav) |
| N-41 | ml-IN | റിപ്പോർട്ട്: K+ ↑↑. | none | റിപ്പോർട്ട് കെ പ്ലസ് | [194504-api-243.wav](../../out/findings/F18/clips/194504-api-243.wav) |
| N-41 | ml-IN | റിപ്പോർട്ട്: BP 80/50 → 120/80. | none | റിപ്പോർട്ട് ബി പി എൺപത് ബൈ അമ്പത് ഗിവ്സ് ഒരുനൂറ്റി ഇരുപത് ബൈ എൺപത് | [194504-api-244.wav](../../out/findings/F18/clips/194504-api-244.wav) |
| N-41 | ml-IN | റിപ്പോർട്ട്: 101.2°F. | none | റിപ്പോർട്ട് നൂറ്റി ഒന്ന് ദശാംശം രണ്ട് ഡിഗ്രി ഫർഹൈറ്റ് | [194504-api-245.wav](../../out/findings/F18/clips/194504-api-245.wav) |
| N-41 | ml-IN | റിപ്പോർട്ട്: SpO₂ 92%. | none | റിപ്പോർട്ട് എസ് പി ഒ തൊണ്ണൂറ്റിരണ്ട് പെർസെന്റ് | [194504-api-246.wav](../../out/findings/F18/clips/194504-api-246.wav) |
| N-42 | mr-IN | अहवाल: BP ↓. | none | अहवाल बी पी | [194504-api-247.wav](../../out/findings/F18/clips/194504-api-247.wav) |
| N-42 | mr-IN | अहवाल: Sugar ↑. | none | अहवाल शुगर | [194504-api-248.wav](../../out/findings/F18/clips/194504-api-248.wav) |
| N-42 | mr-IN | अहवाल: K+ ↑↑. | none | अहवाल के प्लस | [194504-api-249.wav](../../out/findings/F18/clips/194504-api-249.wav) |
| N-42 | mr-IN | अहवाल: BP 80/50 → 120/80. | none | अहवाल बी पी ऐंशी वाय पन्नास गिव्हज एकशे वीस बाय ऐंशी | [194504-api-250.wav](../../out/findings/F18/clips/194504-api-250.wav) |
| N-42 | mr-IN | अहवाल: 101.2°F. | none | अहवाल एकशे एक दशांश दोन डिग्री फॅरनहाइट | [194504-api-251.wav](../../out/findings/F18/clips/194504-api-251.wav) |
| N-42 | mr-IN | अहवाल: SpO₂ 92%. | none | अहवाल एस पी ओ ब्याण्णव परसंट | [194504-api-252.wav](../../out/findings/F18/clips/194504-api-252.wav) |
| N-43 | pa-IN | ਰਿਪੋਰਟ: BP ↓. | none | ਰਿਪੋਰਟ ਬੀ ਪੀ | [194504-api-253.wav](../../out/findings/F18/clips/194504-api-253.wav) |
| N-43 | pa-IN | ਰਿਪੋਰਟ: Sugar ↑. | none | ਰਿਪੋਰਟ ਸ਼ੂਗਰ | [194504-api-254.wav](../../out/findings/F18/clips/194504-api-254.wav) |
| N-43 | pa-IN | ਰਿਪੋਰਟ: K+ ↑↑. | none | ਰਿਪੋਰਟ ਕੇ ਪਲੱਸ | [194504-api-255.wav](../../out/findings/F18/clips/194504-api-255.wav) |
| N-43 | pa-IN | ਰਿਪੋਰਟ: BP 80/50 → 120/80. | none | ਰਿਪੋਰਟ ਬੀ ਪੀ ਅੱਸੀ ਬਾਏ ਪੰਜਾਹ ਗਿਵਸ ਇੱਕ ਸੌ ਵੀਹ ਬਾਏ ਅੱਸੀ | [194504-api-256.wav](../../out/findings/F18/clips/194504-api-256.wav) |
| N-43 | pa-IN | ਰਿਪੋਰਟ: 101.2°F. | none | ਰਿਪੋਰਟ ਇੱਕ ਸੌ ਇੱਕ ਦਸ਼ਮਲਵ ਦੋ ਡਿਗਰੀ ਫੈਰਨਹਾਈਟ। | [194504-api-257.wav](../../out/findings/F18/clips/194504-api-257.wav) |
| N-43 | pa-IN | ਰਿਪੋਰਟ: SpO₂ 92%. | none | ਰਿਪੋਰਟ ਐਸ ਪੀ ਓ ਬਾਨਵੇਂ ਪਰਸੈਂਟ | [194504-api-258.wav](../../out/findings/F18/clips/194504-api-258.wav) |
| N-44 | od-IN | ରିପୋର୍ଟ: BP ↓. | none | ରିପୋର୍ଟ ବି ପି | [194504-api-259.wav](../../out/findings/F18/clips/194504-api-259.wav) |
| N-44 | od-IN | ରିପୋର୍ଟ: Sugar ↑. | none | ରିପୋର୍ଟ ସୁଗାର୍ | [194504-api-260.wav](../../out/findings/F18/clips/194504-api-260.wav) |
| N-44 | od-IN | ରିପୋର୍ଟ: K+ ↑↑. | none | ରିପୋର୍ଟ କେ ପ୍ଲସ୍ | [194504-api-261.wav](../../out/findings/F18/clips/194504-api-261.wav) |
| N-44 | od-IN | ରିପୋର୍ଟ: BP 80/50 → 120/80. | none | ରିପୋର୍ଟ ବି ପି ଅଶୀ ବାଇ ପଚାସ୍ ଗିଭ୍ସ୍ ଶହେ କୋଡ଼ିଏ ବାଇ ଅଶୀ | [194504-api-262.wav](../../out/findings/F18/clips/194504-api-262.wav) |
| N-44 | od-IN | ରିପୋର୍ଟ: 101.2°F. | none | ରିପୋର୍ଟ ଶହେ ଏକ ଦଶମିକ ଦୁଇ ଡିଗ୍ରୀ ଫାରେନହାଇଟ୍ | [194504-api-263.wav](../../out/findings/F18/clips/194504-api-263.wav) |
| N-44 | od-IN | ରିପୋର୍ଟ: SpO₂ 92%. | none | ରିପୋର୍ଟ ଏସ୍ ପି ଓ ବୟାନବେ ପରସେଣ୍ଟ | [194504-api-264.wav](../../out/findings/F18/clips/194504-api-264.wav) |

## F19. Powers and the micro sign are lost in units

**Severity: Critical.** '10⁶ IU' is said as '10 IU', '0.1 µg/kg/min' as '0.1 g per kg per min', '/µL' as 'per L', '/mm³' drops the cube.

Source runs: `skill-1798466870115-1` (2026-12-28-193750-api-live), `skill-1798467304881-1` (2026-12-28-194504-api-live). Every request and reply: [F19/evidence.json](F19/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-23 | en-IN | Report: ½ tablet. | none | Report, tablet. | [193750-api-145.wav](../../out/findings/F19/clips/193750-api-145.wav) |
| N-23 | en-IN | Report: ¼ tablet. | none | Report tablet | [193750-api-146.wav](../../out/findings/F19/clips/193750-api-146.wav) |
| N-23 | en-IN | Report: ¾ tablet. | none | Report, tablet. | [193750-api-147.wav](../../out/findings/F19/clips/193750-api-147.wav) |
| N-23 | en-IN | Report: 2½ ml. | none | Report two ml | [193750-api-148.wav](../../out/findings/F19/clips/193750-api-148.wav) |
| N-23 | en-IN | Report: 10⁶ IU. | none | Report ten I U. | [193750-api-149.wav](../../out/findings/F19/clips/193750-api-149.wav) |
| N-23 | en-IN | Report: 1.73 m². | none | Report one point seven three M | [193750-api-150.wav](../../out/findings/F19/clips/193750-api-150.wav) |
| N-24 | hi-IN | रिपोर्ट: ½ tablet. | none | रिपोर्ट टैबलेट | [193750-api-157.wav](../../out/findings/F19/clips/193750-api-157.wav) |
| N-24 | hi-IN | रिपोर्ट: ¼ tablet. | none | रिपोर्ट टैबलेट | [193750-api-158.wav](../../out/findings/F19/clips/193750-api-158.wav) |
| N-24 | hi-IN | रिपोर्ट: ¾ tablet. | none | रिपोर्ट टैबलेट। | [193750-api-159.wav](../../out/findings/F19/clips/193750-api-159.wav) |
| N-24 | hi-IN | रिपोर्ट: 2½ ml. | none | रिपोर्ट डू एम एल | [193750-api-160.wav](../../out/findings/F19/clips/193750-api-160.wav) |
| N-24 | hi-IN | रिपोर्ट: 10⁶ IU. | none | रिपोर्ट दस आयून। | [193750-api-161.wav](../../out/findings/F19/clips/193750-api-161.wav) |
| N-24 | hi-IN | रिपोर्ट: 1.73 m². | none | रिपोर्ट एक पॉइंट सात तीन एम। | [193750-api-162.wav](../../out/findings/F19/clips/193750-api-162.wav) |
| N-25 | bn-IN | রিপোর্ট: ½ tablet. | none | রিপোর্ট ট্যাবলেট। | [193750-api-163.wav](../../out/findings/F19/clips/193750-api-163.wav) |
| N-25 | bn-IN | রিপোর্ট: ¼ tablet. | none | রিপোর্ট ট্যাবলেট | [193750-api-164.wav](../../out/findings/F19/clips/193750-api-164.wav) |
| N-25 | bn-IN | রিপোর্ট: ¾ tablet. | none | রিপোর্ট ট্যাবলেট | [193750-api-165.wav](../../out/findings/F19/clips/193750-api-165.wav) |
| N-25 | bn-IN | রিপোর্ট: 2½ ml. | none | রিপোর্ট দু এম এ লা | [193750-api-166.wav](../../out/findings/F19/clips/193750-api-166.wav) |
| N-25 | bn-IN | রিপোর্ট: 10⁶ IU. | none | রিপোর্ট টট আই ইউ। | [193750-api-167.wav](../../out/findings/F19/clips/193750-api-167.wav) |
| N-25 | bn-IN | রিপোর্ট: 1.73 m². | none | রিপোর্ট এক পয়েন্ট সাত তিন এম | [193750-api-168.wav](../../out/findings/F19/clips/193750-api-168.wav) |
| N-26 | ta-IN | அறிக்கை: ½ tablet. | none | அறிக்கை டேப்லெட் | [193750-api-175.wav](../../out/findings/F19/clips/193750-api-175.wav) |
| N-26 | ta-IN | அறிக்கை: ¼ tablet. | none | அறிக்கை டேப்லெட் | [193750-api-176.wav](../../out/findings/F19/clips/193750-api-176.wav) |
| N-26 | ta-IN | அறிக்கை: ¾ tablet. | none | அறிக்கை டேப்லெட் | [193750-api-177.wav](../../out/findings/F19/clips/193750-api-177.wav) |
| N-26 | ta-IN | அறிக்கை: 2½ ml. | none | அறிக்கை, டுயமில். | [193750-api-178.wav](../../out/findings/F19/clips/193750-api-178.wav) |
| N-26 | ta-IN | அறிக்கை: 10⁶ IU. | none | அறிக்கை தந்தையு | [193750-api-179.wav](../../out/findings/F19/clips/193750-api-179.wav) |
| N-26 | ta-IN | அறிக்கை: 1.73 m². | none | அறிக்கை ஒன்று பாயிண்ட் ஏழு மூன்று எம் | [193750-api-180.wav](../../out/findings/F19/clips/193750-api-180.wav) |
| N-27 | te-IN | నివేదిక: ½ tablet. | none | నివేదిక టాబ్లెట్ | [193750-api-181.wav](../../out/findings/F19/clips/193750-api-181.wav) |
| N-27 | te-IN | నివేదిక: ¼ tablet. | none | నివేదిక టాబ్లెట్ | [193750-api-182.wav](../../out/findings/F19/clips/193750-api-182.wav) |
| N-27 | te-IN | నివేదిక: ¾ tablet. | none | నివేదిక టాబ్లెట్ | [193750-api-183.wav](../../out/findings/F19/clips/193750-api-183.wav) |
| N-27 | te-IN | నివేదిక: 2½ ml. | none | నివేదిక రూ ఎం ఎల్ | [193750-api-184.wav](../../out/findings/F19/clips/193750-api-184.wav) |
| N-27 | te-IN | నివేదిక: 10⁶ IU. | none | నివేదిక పది ఐ యూ | [193750-api-185.wav](../../out/findings/F19/clips/193750-api-185.wav) |
| N-27 | te-IN | నివేదిక: 1.73 m². | none | నివేదిక ఒకటి పాయింట్ ఏడు మూడు ఎం | [193750-api-186.wav](../../out/findings/F19/clips/193750-api-186.wav) |
| N-28 | gu-IN | રિપોર્ટ: ½ tablet. | none | રિપોર્ટ ટેબ્લેટ | [193750-api-187.wav](../../out/findings/F19/clips/193750-api-187.wav) |
| N-28 | gu-IN | રિપોર્ટ: ¼ tablet. | none | રિપોર્ટ ટેબ્લેટ | [193750-api-188.wav](../../out/findings/F19/clips/193750-api-188.wav) |
| N-28 | gu-IN | રિપોર્ટ: ¾ tablet. | none | રિપોર્ટ ટેબ્લેટ | [193750-api-189.wav](../../out/findings/F19/clips/193750-api-189.wav) |
| N-28 | gu-IN | રિપોર્ટ: 2½ ml. | none | રિપોર્ટ ડુ એમ એલ | [193750-api-190.wav](../../out/findings/F19/clips/193750-api-190.wav) |
| N-28 | gu-IN | રિપોર્ટ: 10⁶ IU. | none | રિપોર્ટ દસ આઈ યુ | [193750-api-191.wav](../../out/findings/F19/clips/193750-api-191.wav) |
| N-28 | gu-IN | રિપોર્ટ: 1.73 m². | none | રિપોર્ટ એક પોઇન્ટ સાત ત્રણ એમ | [193750-api-192.wav](../../out/findings/F19/clips/193750-api-192.wav) |
| N-29 | kn-IN | ವರದಿ: ½ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [193750-api-199.wav](../../out/findings/F19/clips/193750-api-199.wav) |
| N-29 | kn-IN | ವರದಿ: ¼ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [193750-api-200.wav](../../out/findings/F19/clips/193750-api-200.wav) |
| N-29 | kn-IN | ವರದಿ: ¾ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [193750-api-201.wav](../../out/findings/F19/clips/193750-api-201.wav) |
| N-29 | kn-IN | ವರದಿ: 2½ ml. | none | ವರದಿ ರೂ ಎಂ ಎಲ್ | [193750-api-202.wav](../../out/findings/F19/clips/193750-api-202.wav) |
| N-29 | kn-IN | ವರದಿ: 10⁶ IU. | none | ವರದಿ ತಸ್ ಐಯು | [193750-api-203.wav](../../out/findings/F19/clips/193750-api-203.wav) |
| N-29 | kn-IN | ವರದಿ: 1.73 m². | none | ವರದಿ ಒಂದು ಪಾಯಿಂಟ್ ಏಳು ಮೂರು ಎಂ | [193750-api-204.wav](../../out/findings/F19/clips/193750-api-204.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: ½ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [193750-api-205.wav](../../out/findings/F19/clips/193750-api-205.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: ¼ tablet. | none | റിപ്പോർട്ട്, ടാബ്ലറ്റ്. | [193750-api-206.wav](../../out/findings/F19/clips/193750-api-206.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: ¾ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [193750-api-207.wav](../../out/findings/F19/clips/193750-api-207.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: 2½ ml. | none | റിപ്പോർട്ട് ഡു എം എൽ | [193750-api-208.wav](../../out/findings/F19/clips/193750-api-208.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: 10⁶ IU. | none | റിപ്പോർട്ട് അത് ഐ യു | [193750-api-209.wav](../../out/findings/F19/clips/193750-api-209.wav) |
| N-30 | ml-IN | റിപ്പോർട്ട്: 1.73 m². | none | റിപ്പോർട്ട് ഒന്ന് പോയിന്റ് ഏഴ് മൂന്ന് എം | [193750-api-210.wav](../../out/findings/F19/clips/193750-api-210.wav) |
| N-31 | mr-IN | अहवाल: ½ tablet. | none | अहवाल टॅबलेट | [193750-api-217.wav](../../out/findings/F19/clips/193750-api-217.wav) |
| N-31 | mr-IN | अहवाल: ¼ tablet. | none | अहवाल टॅबलेट | [193750-api-218.wav](../../out/findings/F19/clips/193750-api-218.wav) |
| N-31 | mr-IN | अहवाल: ¾ tablet. | none | अहवाल टॅबलेट | [193750-api-219.wav](../../out/findings/F19/clips/193750-api-219.wav) |
| N-31 | mr-IN | अहवाल: 2½ ml. | none | अहवाल दोन एम एल | [193750-api-220.wav](../../out/findings/F19/clips/193750-api-220.wav) |
| N-31 | mr-IN | अहवाल: 10⁶ IU. | none | अहवाल दस आय यू | [193750-api-221.wav](../../out/findings/F19/clips/193750-api-221.wav) |
| N-31 | mr-IN | अहवाल: 1.73 m². | none | अहवाल एक पॉईंट सात तीन एम | [193750-api-222.wav](../../out/findings/F19/clips/193750-api-222.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: ½ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [193750-api-229.wav](../../out/findings/F19/clips/193750-api-229.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: ¼ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [193750-api-230.wav](../../out/findings/F19/clips/193750-api-230.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: ¾ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [193750-api-231.wav](../../out/findings/F19/clips/193750-api-231.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: 2½ ml. | none | ਰਿਪੋਰਟ ਦੋ ਐਮ ਐਲ। | [193750-api-232.wav](../../out/findings/F19/clips/193750-api-232.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: 10⁶ IU. | none | ਰਿਪੋਰਟ ਦਸ ਆਈ ਯੂ | [193750-api-233.wav](../../out/findings/F19/clips/193750-api-233.wav) |
| N-32 | pa-IN | ਰਿਪੋਰਟ: 1.73 m². | none | ਰਿਪੋਰਟ ਇੱਕ ਪੁਆਇੰਟ ਸੱਤ ਤਿੰਨ ਐਮ। | [193750-api-234.wav](../../out/findings/F19/clips/193750-api-234.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: ½ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [193750-api-241.wav](../../out/findings/F19/clips/193750-api-241.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: ¼ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [193750-api-242.wav](../../out/findings/F19/clips/193750-api-242.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: ¾ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [193750-api-243.wav](../../out/findings/F19/clips/193750-api-243.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: 2½ ml. | none | ରିପୋର୍ଟ ଡ୍ୟାଟ୍ ଏମ୍ ଏଲ୍ | [193750-api-244.wav](../../out/findings/F19/clips/193750-api-244.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: 10⁶ IU. | none | ରିପୋର୍ଟ ଦଶ ଆଇ ୟୁ | [193750-api-245.wav](../../out/findings/F19/clips/193750-api-245.wav) |
| N-33 | od-IN | ରିପୋର୍ଟ: 1.73 m². | none | ରିପୋର୍ଟ ଏକ ପଏଣ୍ଟ ସାତ ତିନି ଏମ୍ | [193750-api-246.wav](../../out/findings/F19/clips/193750-api-246.wav) |
| N-1 | en-IN | Report: Hb 9.5 g/dL. | none | Report H B nine point five G by D L | [194504-api-1.wav](../../out/findings/F19/clips/194504-api-1.wav) |
| N-1 | en-IN | Report: HbA1c 7.2%. | none | Report H b a one c seven point two percent | [194504-api-2.wav](../../out/findings/F19/clips/194504-api-2.wav) |
| N-1 | en-IN | Report: TSH 4.5 µIU/mL. | none | Report T S H four point five I U by M L | [194504-api-3.wav](../../out/findings/F19/clips/194504-api-3.wav) |
| N-1 | en-IN | Report: Na+ 135 mEq/L. | none | Report N A plus one hundred and thirty five M E key by L | [194504-api-4.wav](../../out/findings/F19/clips/194504-api-4.wav) |
| N-1 | en-IN | Report: Platelets 1.5 lakh/µL. | none | Report platelets one point five lakh by L | [194504-api-5.wav](../../out/findings/F19/clips/194504-api-5.wav) |
| N-1 | en-IN | Report: WBC 11,000/mm³. | none | Report W B C eleven thousand by M | [194504-api-6.wav](../../out/findings/F19/clips/194504-api-6.wav) |
| N-2 | hi-IN | रिपोर्ट: Hb 9.5 g/dL. | none | रिपोर्ट एच बी नौ पॉइंट पाँच जी बाय डी एल। | [194504-api-7.wav](../../out/findings/F19/clips/194504-api-7.wav) |
| N-2 | hi-IN | रिपोर्ट: HbA1c 7.2%. | none | रिपोर्ट एच बी ए वन सी सात दशमलव दो परसेंट। | [194504-api-8.wav](../../out/findings/F19/clips/194504-api-8.wav) |
| N-2 | hi-IN | रिपोर्ट: TSH 4.5 µIU/mL. | none | रिपोर्ट टी एस एच चार पॉइंट पाँच आई यू बाय एम एल। | [194504-api-9.wav](../../out/findings/F19/clips/194504-api-9.wav) |
| N-2 | hi-IN | रिपोर्ट: Na+ 135 mEq/L. | none | रिपोर्ट ना प्लस एक सौ पैंतीस एम ई क्यू बाय एल। | [194504-api-10.wav](../../out/findings/F19/clips/194504-api-10.wav) |
| N-2 | hi-IN | रिपोर्ट: Platelets 1.5 lakh/µL. | none | रिपोर्ट प्लेटलेट्स एक पॉइंट पाँच लाख बाय एल। | [194504-api-11.wav](../../out/findings/F19/clips/194504-api-11.wav) |
| N-2 | hi-IN | रिपोर्ट: WBC 11,000/mm³. | none | रिपोर्ट डब्ल्यू बी सी ग्यारह हज़ार बाय | [194504-api-12.wav](../../out/findings/F19/clips/194504-api-12.wav) |
| N-3 | bn-IN | রিপোর্ট: Hb 9.5 g/dL. | none | রিপোর্ট এইচ পি নয় পয়েন্ট পাঁচ জি বাই ডি এল | [194504-api-13.wav](../../out/findings/F19/clips/194504-api-13.wav) |
| N-3 | bn-IN | রিপোর্ট: HbA1c 7.2%. | none | রিপোর্ট এইচ বি এ ওয়ান সি সাত দশমিক দুই পার্সেন্ট। | [194504-api-14.wav](../../out/findings/F19/clips/194504-api-14.wav) |
| N-3 | bn-IN | রিপোর্ট: TSH 4.5 µIU/mL. | none | রিপোর্ট টি এস এইচ চার পয়েন্ট পাঁচ আই ইউ বাই এম এল। | [194504-api-15.wav](../../out/findings/F19/clips/194504-api-15.wav) |
| N-3 | bn-IN | রিপোর্ট: Na+ 135 mEq/L. | none | রিপোর্ট না প্লাস একশো পঁয়ত্রিশ এম ই কি বাই এল | [194504-api-16.wav](../../out/findings/F19/clips/194504-api-16.wav) |
| N-3 | bn-IN | রিপোর্ট: Platelets 1.5 lakh/µL. | none | রিপোর্ট প্লেটলেটস এক পয়েন্ট পাঁচ লাখ বাই এল | [194504-api-17.wav](../../out/findings/F19/clips/194504-api-17.wav) |
| N-3 | bn-IN | রিপোর্ট: WBC 11,000/mm³. | none | রিপোর্ট ডব্লিউ বি সি এগারো হাজার বাই | [194504-api-18.wav](../../out/findings/F19/clips/194504-api-18.wav) |
| N-4 | ta-IN | அறிக்கை: Hb 9.5 g/dL. | none | அறிக்கை எச் பி ஒன்பது பாயிண்ட் ஐந்து ஜி பை டி எல் | [194504-api-19.wav](../../out/findings/F19/clips/194504-api-19.wav) |
| N-4 | ta-IN | அறிக்கை: HbA1c 7.2%. | none | அறிக்கை எச் பி ஏ ஒன் சி ஏழு புள்ளி இரண்டு பெர்சென்ட் | [194504-api-20.wav](../../out/findings/F19/clips/194504-api-20.wav) |
| N-4 | ta-IN | அறிக்கை: TSH 4.5 µIU/mL. | none | அறிக்கை டி எஸ் எச் நான்கு பாயிண்ட் ஐந்து ஐ யூ பை எம் எல் | [194504-api-21.wav](../../out/findings/F19/clips/194504-api-21.wav) |
| N-4 | ta-IN | அறிக்கை: Na+ 135 mEq/L. | none | அறிக்கை நே பிளஸ் நூற்று முப்பத்து ஐந்து இ மூக் பை எல் | [194504-api-22.wav](../../out/findings/F19/clips/194504-api-22.wav) |
| N-4 | ta-IN | அறிக்கை: Platelets 1.5 lakh/µL. | none | அறிக்கை பிளேட்லெட்ஸ் ஒன்று பாயிண்ட் ஐந்து லேக் பை எல் | [194504-api-23.wav](../../out/findings/F19/clips/194504-api-23.wav) |
| N-4 | ta-IN | அறிக்கை: WBC 11,000/mm³. | none | அறிக்கை டபிள்யூ பி சி பதினொன்றாயிரம் பை | [194504-api-24.wav](../../out/findings/F19/clips/194504-api-24.wav) |
| N-5 | te-IN | నివేదిక: Hb 9.5 g/dL. | none | నివేదిక హెచ్ బి తొమ్మిది పాయింట్ ఐదు జీ బై డి ఎల్ | [194504-api-25.wav](../../out/findings/F19/clips/194504-api-25.wav) |
| N-5 | te-IN | నివేదిక: HbA1c 7.2%. | none | నివేదిక హెచ్ బి ఏ వన్ సి ఏడు దశాంశం రెండు పర్సెంట్ | [194504-api-26.wav](../../out/findings/F19/clips/194504-api-26.wav) |
| N-5 | te-IN | నివేదిక: TSH 4.5 µIU/mL. | none | నివేదిక టి ఎస్ హెచ్ నాలుగు పాయింట్ ఐదు ఐ యు బై ఎం ఎల్ | [194504-api-27.wav](../../out/findings/F19/clips/194504-api-27.wav) |
| N-5 | te-IN | నివేదిక: Na+ 135 mEq/L. | none | నివేదిక ఎన్ ఏ ప్లస్ నూట ముప్పై ఐదు ఏ ఈ కీ బై ఎల్ | [194504-api-28.wav](../../out/findings/F19/clips/194504-api-28.wav) |
| N-5 | te-IN | నివేదిక: Platelets 1.5 lakh/µL. | none | నివేదిక ప్లేట్లెట్స్ ఒకటి పాయింట్ ఐదు లాక్ బై ఎల్ | [194504-api-29.wav](../../out/findings/F19/clips/194504-api-29.wav) |
| N-5 | te-IN | నివేదిక: WBC 11,000/mm³. | none | నివేదిక డబ్ల్యూబీసీ పదకొండు వేలు బై మా | [194504-api-30.wav](../../out/findings/F19/clips/194504-api-30.wav) |
| N-6 | gu-IN | રિપોર્ટ: Hb 9.5 g/dL. | none | રિપોર્ટ એચ બી નવ પોઇન્ટ પાંચ જી બાય ડી એલ | [194504-api-31.wav](../../out/findings/F19/clips/194504-api-31.wav) |
| N-6 | gu-IN | રિપોર્ટ: HbA1c 7.2%. | none | રિપોર્ટ એચ બી એ વન સી સાત દશાંશ બે પરસેન્ટ | [194504-api-32.wav](../../out/findings/F19/clips/194504-api-32.wav) |
| N-6 | gu-IN | રિપોર્ટ: TSH 4.5 µIU/mL. | none | રિપોર્ટ ટી એસ એચ ચાર પોઇન્ટ પાંચ આઈ યુ બાય એમ એલ | [194504-api-33.wav](../../out/findings/F19/clips/194504-api-33.wav) |
| N-6 | gu-IN | રિપોર્ટ: Na+ 135 mEq/L. | none | રિપોર્ટ ના પ્લસ એક સો પાંત્રીસ એમ ઈ ઈ કે બાય એલ | [194504-api-34.wav](../../out/findings/F19/clips/194504-api-34.wav) |
| N-6 | gu-IN | રિપોર્ટ: Platelets 1.5 lakh/µL. | none | રિપોર્ટ પ્લેટલેટ્સ એક પોઇન્ટ પાંચ લાખ બાય એલ | [194504-api-35.wav](../../out/findings/F19/clips/194504-api-35.wav) |
| N-6 | gu-IN | રિપોર્ટ: WBC 11,000/mm³. | none | રિપોર્ટ ડબલ્યુ બી સી અગિયાર હજાર બાય | [194504-api-36.wav](../../out/findings/F19/clips/194504-api-36.wav) |
| N-7 | kn-IN | ವರದಿ: Hb 9.5 g/dL. | none | ವರದಿ ಎಚ್ ಬಿ ಒಂಬತ್ತು ಪಾಯಿಂಟ್ ಐದು ಜಿ ಬೈ ಡಿ ಎಲ್ | [194504-api-37.wav](../../out/findings/F19/clips/194504-api-37.wav) |
| N-7 | kn-IN | ವರದಿ: HbA1c 7.2%. | none | ವರದಿ ಎಚ್ ಬಿ ಎ ಒನ್ ಸಿ ಏಳು ದಶಾಂಶ ಎರಡು ಪರ್ಸೆಂಟ್ | [194504-api-38.wav](../../out/findings/F19/clips/194504-api-38.wav) |
| N-7 | kn-IN | ವರದಿ: TSH 4.5 µIU/mL. | none | ವರದಿ ಟಿ ಎಸ್ ಎಚ್ ನಾಲ್ಕು ಪಾಯಿಂಟ್ ಐದು ಐ ಯು ಬೈ ಎಂ ಎಲ್ | [194504-api-39.wav](../../out/findings/F19/clips/194504-api-39.wav) |
| N-7 | kn-IN | ವರದಿ: Na+ 135 mEq/L. | none | ವರದಿ ನಾ ಪ್ಲಸ್ ನೂರ ಮೂವತ್ತೈದು ಎಂ ಈ ಕ ಬೈ ಎಲ್ | [194504-api-40.wav](../../out/findings/F19/clips/194504-api-40.wav) |
| N-7 | kn-IN | ವರದಿ: Platelets 1.5 lakh/µL. | none | ವರದಿ ಪ್ಲೇಟ್ಲೆಟ್ಸ್ ಒಂದು ಪಾಯಿಂಟ್ ಐದು ಲಾಕ್ ಬೈ ಎಲ್ | [194504-api-41.wav](../../out/findings/F19/clips/194504-api-41.wav) |
| N-7 | kn-IN | ವರದಿ: WBC 11,000/mm³. | none | ವರದಿ ಡಬ್ಲ್ಯೂ ಬಿ ಸಿ ಹನ್ನೊಂದು ಸಾವಿರದ ಬೈ | [194504-api-42.wav](../../out/findings/F19/clips/194504-api-42.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: Hb 9.5 g/dL. | none | റിപ്പോർട്ട് എച്ച് ബി ഒമ്പത് പോയിന്റ് അഞ്ച് ജി ബൈ ഡി എൽ | [194504-api-43.wav](../../out/findings/F19/clips/194504-api-43.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: HbA1c 7.2%. | none | റിപ്പോർട്ട് എച്ച് ബി എ വൺ സി ഏഴ് ദശാംശം രണ്ട് പെർസെന്റ് | [194504-api-44.wav](../../out/findings/F19/clips/194504-api-44.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: TSH 4.5 µIU/mL. | none | റിപ്പോർട്ട് ടി എസ് എച്ച് നാല് പോയിന്റ് അഞ്ച് ഐ യു ബൈ എം എൽ | [194504-api-45.wav](../../out/findings/F19/clips/194504-api-45.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: Na+ 135 mEq/L. | none | റിപ്പോർട്ട് നാ പ്ലസ് നൂറ്റി മുപ്പത്തി അഞ്ച് എം ഇ സി ഇക് ബൈ എൽ | [194504-api-46.wav](../../out/findings/F19/clips/194504-api-46.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: Platelets 1.5 lakh/µL. | none | റിപ്പോർട്ട് പ്ലേറ്റ്ലെറ്റ്സ് ഒന്ന് പോയിന്റ് അഞ്ച് ലാക്ക് ബൈ എൽ | [194504-api-47.wav](../../out/findings/F19/clips/194504-api-47.wav) |
| N-8 | ml-IN | റിപ്പോർട്ട്: WBC 11,000/mm³. | none | റിപ്പോർട്ട് ഡബ്ല്യു ബി സി പതിനൊന്നായിരം ബൈ | [194504-api-48.wav](../../out/findings/F19/clips/194504-api-48.wav) |
| N-9 | mr-IN | अहवाल: Hb 9.5 g/dL. | none | अहो हवाल एच बी नऊ पॉईंट पाच जी बाय डी एल | [194504-api-49.wav](../../out/findings/F19/clips/194504-api-49.wav) |
| N-9 | mr-IN | अहवाल: HbA1c 7.2%. | none | अहवाल एच बी ए वन सी सात दशांश दोन पर्सेंट | [194504-api-50.wav](../../out/findings/F19/clips/194504-api-50.wav) |
| N-9 | mr-IN | अहवाल: TSH 4.5 µIU/mL. | none | अहवाल टी एस एच चार पॉईंट पाच आय यू बाय एम एल | [194504-api-51.wav](../../out/findings/F19/clips/194504-api-51.wav) |
| N-9 | mr-IN | अहवाल: Na+ 135 mEq/L. | none | अहवाल न प्लस एकशे पस्तीस एम इक बाय एल | [194504-api-52.wav](../../out/findings/F19/clips/194504-api-52.wav) |
| N-9 | mr-IN | अहवाल: Platelets 1.5 lakh/µL. | none | अहवाल प्लेटलेट्स एक पॉईंट पाच लाख बाय एल | [194504-api-53.wav](../../out/findings/F19/clips/194504-api-53.wav) |
| N-9 | mr-IN | अहवाल: WBC 11,000/mm³. | none | अहवाल डब्ल्यू बी सी अकरा हजार बाय | [194504-api-54.wav](../../out/findings/F19/clips/194504-api-54.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: Hb 9.5 g/dL. | none | ਰਿਪੋਰਟ ਐਚ ਬੀ ਨੌਂ ਪੁਆਇੰਟ ਪੰਜ ਜੀ ਬਾਈ ਡੀ ਐਲ। | [194504-api-55.wav](../../out/findings/F19/clips/194504-api-55.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: HbA1c 7.2%. | none | ਰਿਪੋਰਟ ਐਚ ਬੀ ਏ ਵਨ ਸੀ ਸੱਤ ਦਸ਼ਮਲਵ ਦੋ ਪਰਸੈਂਟ। | [194504-api-56.wav](../../out/findings/F19/clips/194504-api-56.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: TSH 4.5 µIU/mL. | none | ਰਿਪੋਰਟ ਟੀ ਐਸ ਐਚ ਚਾਰ ਪੁਆਇੰਟ ਪੰਜ ਆਈ ਯੂ ਬਾਈ ਐਮ ਐਲ। | [194504-api-57.wav](../../out/findings/F19/clips/194504-api-57.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: Na+ 135 mEq/L. | none | ਰਿਪੋਰਟ ਨੈ ਪਲੱਸ ਇੱਕ ਸੌ ਪੈਂਤੀ ਐਮ ਈ ਬਾਈ ਐਲ। | [194504-api-58.wav](../../out/findings/F19/clips/194504-api-58.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: Platelets 1.5 lakh/µL. | none | ਰਿਪੋਰਟ ਪਲੇਟਲੈਟਸ ਇੱਕ ਪੁਆਇੰਟ ਪੰਜ ਲੱਖ ਬਾਏ ਐਲ। | [194504-api-59.wav](../../out/findings/F19/clips/194504-api-59.wav) |
| N-10 | pa-IN | ਰਿਪੋਰਟ: WBC 11,000/mm³. | none | ਰਿਪੋਰਟ ਡਬਲਯੂ ਬੀ ਸੀ ਗਿਆਰਾਂ ਹਜ਼ਾਰ ਬਾਏ। | [194504-api-60.wav](../../out/findings/F19/clips/194504-api-60.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: Hb 9.5 g/dL. | none | ରିପୋର୍ଟ ଏଚ୍ ବି ନଅ ପଏଣ୍ଟ ପାଞ୍ଚ ଜି ବାଇ ଡି ଏଲ୍। | [194504-api-61.wav](../../out/findings/F19/clips/194504-api-61.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: HbA1c 7.2%. | none | ରିପୋର୍ଟ ଏଚ୍ ବି ଏ ୱାନ୍ ସି ସାତ ଦଶମିକ ଦୁଇ ପର୍ସେଣ୍ଟ୍। | [194504-api-62.wav](../../out/findings/F19/clips/194504-api-62.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: TSH 4.5 µIU/mL. | none | ରିପୋର୍ଟ ଟି ଏସ୍ ଏଚ୍ ଚାରି ପଏଣ୍ଟ ପାଞ୍ଚ ଆଇ ୟୁ ବାଇ ଏମ୍ ଏଲ୍। | [194504-api-63.wav](../../out/findings/F19/clips/194504-api-63.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: Na+ 135 mEq/L. | none | ରିପୋର୍ଟ ନା ପ୍ଲସ୍ ଶହେ ପଞ୍ଚତିରିଶ ଏମ୍ ଇ କି ବାଇ ଏଲ୍ | [194504-api-64.wav](../../out/findings/F19/clips/194504-api-64.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: Platelets 1.5 lakh/µL. | none | ରିପୋର୍ଟ ପ୍ଲେଟଲେଟ୍ସ ଏକ ପଏଣ୍ଟ ପାଞ୍ଚ ଲାଖ୍ ବାଇ ଏଲ୍ | [194504-api-65.wav](../../out/findings/F19/clips/194504-api-65.wav) |
| N-11 | od-IN | ରିପୋର୍ଟ: WBC 11,000/mm³. | none | ରିପୋର୍ଟ ଡବ୍ଲୁ ବି ସି ଏଗାର ହଜାର ବାଇ ମମ୍ | [194504-api-66.wav](../../out/findings/F19/clips/194504-api-66.wav) |
| N-12 | en-IN | Report: 1 tab BD. | none | Report one tab B D | [194504-api-67.wav](../../out/findings/F19/clips/194504-api-67.wav) |
| N-12 | en-IN | Report: 1 tab TDS. | none | Report one tab T D S | [194504-api-68.wav](../../out/findings/F19/clips/194504-api-68.wav) |
| N-12 | en-IN | Report: 1 tab HS. | none | Report one tab H S | [194504-api-69.wav](../../out/findings/F19/clips/194504-api-69.wav) |
| N-12 | en-IN | Report: SOS. | none | Report, S O S. | [194504-api-70.wav](../../out/findings/F19/clips/194504-api-70.wav) |
| N-12 | en-IN | Report: 5 mg/kg/day. | none | Report five milligram by kg by day | [194504-api-71.wav](../../out/findings/F19/clips/194504-api-71.wav) |
| N-12 | en-IN | Report: 0.1 µg/kg/min. | none | Report zero point one g by kg by min | [194504-api-72.wav](../../out/findings/F19/clips/194504-api-72.wav) |
| N-13 | hi-IN | रिपोर्ट: 1 tab BD. | none | रिपोर्ट एक टैब बी डी | [194504-api-73.wav](../../out/findings/F19/clips/194504-api-73.wav) |
| N-13 | hi-IN | रिपोर्ट: 1 tab TDS. | none | रिपोर्ट एक टैब टी डी। | [194504-api-74.wav](../../out/findings/F19/clips/194504-api-74.wav) |
| N-13 | hi-IN | रिपोर्ट: 1 tab HS. | none | रिपोर्ट एक टैब एच एस | [194504-api-75.wav](../../out/findings/F19/clips/194504-api-75.wav) |
| N-13 | hi-IN | रिपोर्ट: SOS. | none | रिपोर्ट एस ओ एस | [194504-api-76.wav](../../out/findings/F19/clips/194504-api-76.wav) |
| N-13 | hi-IN | रिपोर्ट: 5 mg/kg/day. | none | रिपोर्ट पाँच मिलीग्राम बाय के जी। | [194504-api-77.wav](../../out/findings/F19/clips/194504-api-77.wav) |
| N-13 | hi-IN | रिपोर्ट: 0.1 µg/kg/min. | none | रिपोर्ट शून्य पॉइंट एक जी बाय के जी बाय मिन। | [194504-api-78.wav](../../out/findings/F19/clips/194504-api-78.wav) |
| N-14 | bn-IN | রিপোর্ট: 1 tab BD. | none | রিপোর্ট এক ট্যাব বি ডি। | [194504-api-79.wav](../../out/findings/F19/clips/194504-api-79.wav) |
| N-14 | bn-IN | রিপোর্ট: 1 tab TDS. | none | রিপোর্ট এক ট্যাব টি ডি এস | [194504-api-80.wav](../../out/findings/F19/clips/194504-api-80.wav) |
| N-14 | bn-IN | রিপোর্ট: 1 tab HS. | none | রিপোর্ট এক ট্যাব এইচ এস | [194504-api-81.wav](../../out/findings/F19/clips/194504-api-81.wav) |
| N-14 | bn-IN | রিপোর্ট: SOS. | none | রিপোর্ট এস ও এস | [194504-api-82.wav](../../out/findings/F19/clips/194504-api-82.wav) |
| N-14 | bn-IN | রিপোর্ট: 5 mg/kg/day. | none | রিপোর্ট পাঁচ মিলিগ্রাম বাই কেজি বাই ডে | [194504-api-83.wav](../../out/findings/F19/clips/194504-api-83.wav) |
| N-14 | bn-IN | রিপোর্ট: 0.1 µg/kg/min. | none | রিপোর্ট শূন্য পয়েন্ট এক জি বাই কেজি বাই মিন | [194504-api-84.wav](../../out/findings/F19/clips/194504-api-84.wav) |
| N-15 | ta-IN | அறிக்கை: 1 tab BD. | none | அறிக்கை ஒன்று டேப் பிடி | [194504-api-85.wav](../../out/findings/F19/clips/194504-api-85.wav) |
| N-15 | ta-IN | அறிக்கை: 1 tab TDS. | none | அறிக்கை ஒன்று டேப் டி டி எஸ் | [194504-api-86.wav](../../out/findings/F19/clips/194504-api-86.wav) |
| N-15 | ta-IN | அறிக்கை: 1 tab HS. | none | அறிக்கை ஒன்று டேப் எச்எஸ் | [194504-api-87.wav](../../out/findings/F19/clips/194504-api-87.wav) |
| N-15 | ta-IN | அறிக்கை: SOS. | none | அறிக்கை எஸ்ஓஎஸ். | [194504-api-88.wav](../../out/findings/F19/clips/194504-api-88.wav) |
| N-15 | ta-IN | அறிக்கை: 5 mg/kg/day. | none | அறிக்கை ஐந்து மில்லிகிராம் பை கேஜி பை டே | [194504-api-89.wav](../../out/findings/F19/clips/194504-api-89.wav) |
| N-15 | ta-IN | அறிக்கை: 0.1 µg/kg/min. | none | அறிக்கை பூஜ்ஜியம் பாயிண்ட் ஒன்று ஜி பை கே ஜி பை மின் | [194504-api-90.wav](../../out/findings/F19/clips/194504-api-90.wav) |
| N-16 | te-IN | నివేదిక: 1 tab BD. | none | నివేదిక ఒకటి ట్యాబ్ బీడీ | [194504-api-91.wav](../../out/findings/F19/clips/194504-api-91.wav) |
| N-16 | te-IN | నివేదిక: 1 tab TDS. | none | నివేదిక ఒకటి ట్యాబ్ టీ డి ఎస్ | [194504-api-92.wav](../../out/findings/F19/clips/194504-api-92.wav) |
| N-16 | te-IN | నివేదిక: 1 tab HS. | none | నివేదిక ఒకటి ట్యాబ్ హెచ్ ఎస్ | [194504-api-93.wav](../../out/findings/F19/clips/194504-api-93.wav) |
| N-16 | te-IN | నివేదిక: SOS. | none | నివేదిక ఎస్ ఓ ఎస్ | [194504-api-94.wav](../../out/findings/F19/clips/194504-api-94.wav) |
| N-16 | te-IN | నివేదిక: 5 mg/kg/day. | none | నివేదిక ఐదు మిల్లీగ్రామ్ బై కేజీ బై డే | [194504-api-95.wav](../../out/findings/F19/clips/194504-api-95.wav) |
| N-16 | te-IN | నివేదిక: 0.1 µg/kg/min. | none | నివేదిక సున్నా పాయింట్ ఒకటి జీ బై కేజీ బై మిన్ | [194504-api-96.wav](../../out/findings/F19/clips/194504-api-96.wav) |
| N-17 | gu-IN | રિપોર્ટ: 1 tab BD. | none | રિપોર્ટ એક ટૅબ બીડી | [194504-api-97.wav](../../out/findings/F19/clips/194504-api-97.wav) |
| N-17 | gu-IN | રિપોર્ટ: 1 tab TDS. | none | રિપોર્ટ એક ટૅબ ટી ડી એસ | [194504-api-98.wav](../../out/findings/F19/clips/194504-api-98.wav) |
| N-17 | gu-IN | રિપોર્ટ: 1 tab HS. | none | રિપોર્ટ એક ટૅબ એચ એસ | [194504-api-99.wav](../../out/findings/F19/clips/194504-api-99.wav) |
| N-17 | gu-IN | રિપોર્ટ: SOS. | none | રિપોર્ટ એસ ઓ એસ | [194504-api-100.wav](../../out/findings/F19/clips/194504-api-100.wav) |
| N-17 | gu-IN | રિપોર્ટ: 5 mg/kg/day. | none | રિપોર્ટ પાંચ મિલિગ્રામ બાય કેજી બાય ડે | [194504-api-101.wav](../../out/findings/F19/clips/194504-api-101.wav) |
| N-17 | gu-IN | રિપોર્ટ: 0.1 µg/kg/min. | none | રિપોર્ટ શૂન્ય પોઇન્ટ એક જી બાય કે જી બાય મિન | [194504-api-102.wav](../../out/findings/F19/clips/194504-api-102.wav) |
| N-18 | kn-IN | ವರದಿ: 1 tab BD. | none | ವರದಿ ಒಂದು ಟ್ಯಾಬ್ ಬಿ ಡಿ | [194504-api-103.wav](../../out/findings/F19/clips/194504-api-103.wav) |
| N-18 | kn-IN | ವರದಿ: 1 tab TDS. | none | ವರದಿ ಒಂದು ಟ್ಯಾಬ್ ಟಿ ಡಿ ಎಸ್ | [194504-api-104.wav](../../out/findings/F19/clips/194504-api-104.wav) |
| N-18 | kn-IN | ವರದಿ: 1 tab HS. | none | ವರದಿ ಒಂದು ಟ್ಯಾಬ್ ಎಚ್ ಎಸ್ | [194504-api-105.wav](../../out/findings/F19/clips/194504-api-105.wav) |
| N-18 | kn-IN | ವರದಿ: SOS. | none | ವರದಿ ಎಸ್ ಓ ಎಸ್ | [194504-api-106.wav](../../out/findings/F19/clips/194504-api-106.wav) |
| N-18 | kn-IN | ವರದಿ: 5 mg/kg/day. | none | ವರದಿ ಐದು ಮಿಲಿಗ್ರಾಂ ಬೈ ಕೆಜಿ ಬೈ ಡೇ | [194504-api-107.wav](../../out/findings/F19/clips/194504-api-107.wav) |
| N-18 | kn-IN | ವರದಿ: 0.1 µg/kg/min. | none | ವರದಿ ಸೊನ್ನೆ ಪಾಯಿಂಟ್ ಒಂದು ಜಿ ಬೈ ಕೆ ಜಿ ಬೈ ಮಿನ್ | [194504-api-108.wav](../../out/findings/F19/clips/194504-api-108.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: 1 tab BD. | none | റിപ്പോർട്ട് ഒന്ന് ടാബ് ബി ഡി | [194504-api-109.wav](../../out/findings/F19/clips/194504-api-109.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: 1 tab TDS. | none | റിപ്പോർട്ട് ഒന്ന് ടാബ് ടി ഡി എസ് | [194504-api-110.wav](../../out/findings/F19/clips/194504-api-110.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: 1 tab HS. | none | റിപ്പോർട്ട് ഒന്ന് ടാബ് എച്ച് എസ് | [194504-api-111.wav](../../out/findings/F19/clips/194504-api-111.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: SOS. | none | റിപ്പോർട്ട് എസ് ഒ എസ് | [194504-api-112.wav](../../out/findings/F19/clips/194504-api-112.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: 5 mg/kg/day. | none | റിപ്പോർട്ട് അഞ്ച് മില്ലിഗ്രാം ബൈ കെ ജി ബൈ ഡേ | [194504-api-113.wav](../../out/findings/F19/clips/194504-api-113.wav) |
| N-19 | ml-IN | റിപ്പോർട്ട്: 0.1 µg/kg/min. | none | റിപ്പോർട്ട് പൂജ്യം പോയിന്റ് ഒന്ന് ജി ബൈ കെ ജി ബൈ മിൻ | [194504-api-114.wav](../../out/findings/F19/clips/194504-api-114.wav) |
| N-20 | mr-IN | अहवाल: 1 tab BD. | none | अहवाल एक टॅब बी डी | [194504-api-115.wav](../../out/findings/F19/clips/194504-api-115.wav) |
| N-20 | mr-IN | अहवाल: 1 tab TDS. | none | अहवाल एक टॅब टी डी एस | [194504-api-116.wav](../../out/findings/F19/clips/194504-api-116.wav) |
| N-20 | mr-IN | अहवाल: 1 tab HS. | none | अहवाल एक टॅब एच एस | [194504-api-117.wav](../../out/findings/F19/clips/194504-api-117.wav) |
| N-20 | mr-IN | अहवाल: SOS. | none | अहवाल एस ओ एस | [194504-api-118.wav](../../out/findings/F19/clips/194504-api-118.wav) |
| N-20 | mr-IN | अहवाल: 5 mg/kg/day. | none | अहवाल पाच मिलिग्रॅम बाय के जी बाय डे | [194504-api-119.wav](../../out/findings/F19/clips/194504-api-119.wav) |
| N-20 | mr-IN | अहवाल: 0.1 µg/kg/min. | none | हवाल शून्य पॉईंट एक जी बाय के जी बाय मेन | [194504-api-120.wav](../../out/findings/F19/clips/194504-api-120.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: 1 tab BD. | none | ਰਿਪੋਰਟ ਇੱਕ ਟੈਬ ਬੀ ਡੀ | [194504-api-121.wav](../../out/findings/F19/clips/194504-api-121.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: 1 tab TDS. | none | ਰਿਪੋਰਟ ਇੱਕ ਟੈਬ ਟੀ ਡੀ ਐਸ | [194504-api-122.wav](../../out/findings/F19/clips/194504-api-122.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: 1 tab HS. | none | ਰਿਪੋਰਟ ਇੱਕ ਟੈਬ ਐਚ ਐਸ | [194504-api-123.wav](../../out/findings/F19/clips/194504-api-123.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: SOS. | none | ਰਿਪੋਰਟ ਐਸ ਓ ਐਸ | [194504-api-124.wav](../../out/findings/F19/clips/194504-api-124.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: 5 mg/kg/day. | none | ਰਿਪੋਰਟ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਬਾਏ ਕੇ ਜੀ ਬਾਏ ਡੇ | [194504-api-125.wav](../../out/findings/F19/clips/194504-api-125.wav) |
| N-21 | pa-IN | ਰਿਪੋਰਟ: 0.1 µg/kg/min. | none | ਰਿਪੋਰਟ ਸਿਫ਼ਰ ਪੁਆਇੰਟ ਇੱਕ ਜੀ ਬਾਈ ਕੇ ਜੀ ਬਾਈ ਮਿਨ। | [194504-api-126.wav](../../out/findings/F19/clips/194504-api-126.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: 1 tab BD. | none | ରିପୋର୍ଟ ଏକ ଟ୍ୟାବ୍ ବି ଡି | [194504-api-127.wav](../../out/findings/F19/clips/194504-api-127.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: 1 tab TDS. | none | ରିପୋର୍ଟ ଏକ ଟ୍ୟାବ୍ ଟି ଡି ଏସ୍ | [194504-api-128.wav](../../out/findings/F19/clips/194504-api-128.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: 1 tab HS. | none | ରିପୋର୍ଟ ଏକ ଟ୍ୟାବ୍ ଏଚ୍ ଏସ୍ | [194504-api-129.wav](../../out/findings/F19/clips/194504-api-129.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: SOS. | none | ରିପୋର୍ଟ ଏସ୍ ଓ ଏସ୍ | [194504-api-130.wav](../../out/findings/F19/clips/194504-api-130.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: 5 mg/kg/day. | none | ରିପୋର୍ଟ ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ବାଏ କେଜି ବାଏ ଡେ | [194504-api-131.wav](../../out/findings/F19/clips/194504-api-131.wav) |
| N-22 | od-IN | ରିପୋର୍ଟ: 0.1 µg/kg/min. | none | ରିପୋର୍ଟ ଶୂନ୍ୟ ପଏଣ୍ଟ ଏ କେ ଜି ବାଇ କେ ଜି ବାଇ ମିନ୍ | [194504-api-132.wav](../../out/findings/F19/clips/194504-api-132.wav) |
| N-45 | en-IN | Report: ½ tablet. | none | Report tablet | [194504-api-265.wav](../../out/findings/F19/clips/194504-api-265.wav) |
| N-45 | en-IN | Report: ¼ tablet. | none | Report tablet | [194504-api-266.wav](../../out/findings/F19/clips/194504-api-266.wav) |
| N-45 | en-IN | Report: ¾ tablet. | none | Report, tablet. | [194504-api-267.wav](../../out/findings/F19/clips/194504-api-267.wav) |
| N-45 | en-IN | Report: 2½ ml. | none | Report two ml | [194504-api-268.wav](../../out/findings/F19/clips/194504-api-268.wav) |
| N-45 | en-IN | Report: 10⁶ IU. | none | Report tense I you. | [194504-api-269.wav](../../out/findings/F19/clips/194504-api-269.wav) |
| N-45 | en-IN | Report: 1.73 m². | none | Report one point seven three M | [194504-api-270.wav](../../out/findings/F19/clips/194504-api-270.wav) |
| N-46 | hi-IN | रिपोर्ट: ½ tablet. | none | रिपोर्ट टैबलेट | [194504-api-277.wav](../../out/findings/F19/clips/194504-api-277.wav) |
| N-46 | hi-IN | रिपोर्ट: ¼ tablet. | none | रिपोर्ट टैबलेट | [194504-api-278.wav](../../out/findings/F19/clips/194504-api-278.wav) |
| N-46 | hi-IN | रिपोर्ट: ¾ tablet. | none | रिपोर्ट टैबलेट | [194504-api-279.wav](../../out/findings/F19/clips/194504-api-279.wav) |
| N-46 | hi-IN | रिपोर्ट: 2½ ml. | none | रिपोर्ट दो एम एल। | [194504-api-280.wav](../../out/findings/F19/clips/194504-api-280.wav) |
| N-46 | hi-IN | रिपोर्ट: 10⁶ IU. | none | रिपोर्ट दस आई यू। | [194504-api-281.wav](../../out/findings/F19/clips/194504-api-281.wav) |
| N-46 | hi-IN | रिपोर्ट: 1.73 m². | none | रिपोर्ट एक पॉइंट सात तीन एम। | [194504-api-282.wav](../../out/findings/F19/clips/194504-api-282.wav) |
| N-47 | bn-IN | রিপোর্ট: ½ tablet. | none | রিপোর্ট ট্যাবলেট | [194504-api-289.wav](../../out/findings/F19/clips/194504-api-289.wav) |
| N-47 | bn-IN | রিপোর্ট: ¼ tablet. | none | রিপোর্ট ট্যাবলেট | [194504-api-290.wav](../../out/findings/F19/clips/194504-api-290.wav) |
| N-47 | bn-IN | রিপোর্ট: ¾ tablet. | none | রিপোর্ট ট্যাবলেট | [194504-api-291.wav](../../out/findings/F19/clips/194504-api-291.wav) |
| N-47 | bn-IN | রিপোর্ট: 2½ ml. | none | রিপোর্ট দিদি এম এল | [194504-api-292.wav](../../out/findings/F19/clips/194504-api-292.wav) |
| N-47 | bn-IN | রিপোর্ট: 10⁶ IU. | none | রিপোর্ট দশ আই ইউ। | [194504-api-293.wav](../../out/findings/F19/clips/194504-api-293.wav) |
| N-47 | bn-IN | রিপোর্ট: 1.73 m². | none | রিপোর্ট এক পয়েন্ট সাত তিন এম | [194504-api-294.wav](../../out/findings/F19/clips/194504-api-294.wav) |
| N-48 | ta-IN | அறிக்கை: ½ tablet. | none | அறிக்கை டேப்லெட் | [194504-api-301.wav](../../out/findings/F19/clips/194504-api-301.wav) |
| N-48 | ta-IN | அறிக்கை: ¼ tablet. | none | அறிக்கை டேப்லெட் | [194504-api-302.wav](../../out/findings/F19/clips/194504-api-302.wav) |
| N-48 | ta-IN | அறிக்கை: ¾ tablet. | none | அறிக்கை டேப்லெட் | [194504-api-303.wav](../../out/findings/F19/clips/194504-api-303.wav) |
| N-48 | ta-IN | அறிக்கை: 2½ ml. | none | அறிக்கை டு மில் ஏ. | [194504-api-304.wav](../../out/findings/F19/clips/194504-api-304.wav) |
| N-48 | ta-IN | அறிக்கை: 10⁶ IU. | none | அறிக்கை தன் ஆயு. | [194504-api-305.wav](../../out/findings/F19/clips/194504-api-305.wav) |
| N-48 | ta-IN | அறிக்கை: 1.73 m². | none | அறிக்கை ஒன்று பாயிண்ட் ஏழு மூன்று எம் | [194504-api-306.wav](../../out/findings/F19/clips/194504-api-306.wav) |
| N-49 | te-IN | నివేదిక: ½ tablet. | none | నివేదిక టాబ్లెట్ | [194504-api-307.wav](../../out/findings/F19/clips/194504-api-307.wav) |
| N-49 | te-IN | నివేదిక: ¼ tablet. | none | నివేదిక టాబ్లెట్ | [194504-api-308.wav](../../out/findings/F19/clips/194504-api-308.wav) |
| N-49 | te-IN | నివేదిక: ¾ tablet. | none | నివేదిక టాబ్లెట్ | [194504-api-309.wav](../../out/findings/F19/clips/194504-api-309.wav) |
| N-49 | te-IN | నివేదిక: 2½ ml. | none | నివేదిక రూ ఎం ఎల్ | [194504-api-310.wav](../../out/findings/F19/clips/194504-api-310.wav) |
| N-49 | te-IN | నివేదిక: 10⁶ IU. | none | నివేదిక తెలియు | [194504-api-311.wav](../../out/findings/F19/clips/194504-api-311.wav) |
| N-49 | te-IN | నివేదిక: 1.73 m². | none | నివేదిక ఒకటి పాయింట్ ఏడు మూడు ఎం | [194504-api-312.wav](../../out/findings/F19/clips/194504-api-312.wav) |
| N-50 | gu-IN | રિપોર્ટ: ½ tablet. | none | રિપોર્ટ ટેબ્લેટ | [194504-api-313.wav](../../out/findings/F19/clips/194504-api-313.wav) |
| N-50 | gu-IN | રિપોર્ટ: ¼ tablet. | none | રિપોર્ટ ટેબ્લેટ | [194504-api-314.wav](../../out/findings/F19/clips/194504-api-314.wav) |
| N-50 | gu-IN | રિપોર્ટ: ¾ tablet. | none | રિપોર્ટ ટેબ્લેટ | [194504-api-315.wav](../../out/findings/F19/clips/194504-api-315.wav) |
| N-50 | gu-IN | રિપોર્ટ: 2½ ml. | none | રિપોર્ટ દો એમ એલ | [194504-api-316.wav](../../out/findings/F19/clips/194504-api-316.wav) |
| N-50 | gu-IN | રિપોર્ટ: 10⁶ IU. | none | રિપોર્ટ દસ આઈ યુ | [194504-api-317.wav](../../out/findings/F19/clips/194504-api-317.wav) |
| N-50 | gu-IN | રિપોર્ટ: 1.73 m². | none | રિપોર્ટ એક પોઇન્ટ સાત ત્રણ એમ | [194504-api-318.wav](../../out/findings/F19/clips/194504-api-318.wav) |
| N-51 | kn-IN | ವರದಿ: ½ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [194504-api-325.wav](../../out/findings/F19/clips/194504-api-325.wav) |
| N-51 | kn-IN | ವರದಿ: ¼ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [194504-api-326.wav](../../out/findings/F19/clips/194504-api-326.wav) |
| N-51 | kn-IN | ವರದಿ: ¾ tablet. | none | ವರದಿ ಟ್ಯಾಬ್ಲೆಟ್ | [194504-api-327.wav](../../out/findings/F19/clips/194504-api-327.wav) |
| N-51 | kn-IN | ವರದಿ: 2½ ml. | none | ವರದಿ, ಎರಡು ಎಂ ಎಲ್. | [194504-api-328.wav](../../out/findings/F19/clips/194504-api-328.wav) |
| N-51 | kn-IN | ವರದಿ: 10⁶ IU. | none | ವರದಿ ದತ್ ಐ ಯು | [194504-api-329.wav](../../out/findings/F19/clips/194504-api-329.wav) |
| N-51 | kn-IN | ವರದಿ: 1.73 m². | none | ವರದಿ ಒಂದು ಪಾಯಿಂಟ್ ಏಳು ಮೂರು ಎಂ | [194504-api-330.wav](../../out/findings/F19/clips/194504-api-330.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: ½ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [194504-api-331.wav](../../out/findings/F19/clips/194504-api-331.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: ¼ tablet. | none | റിപ്പോർട്ട് ടാബ്ലറ്റ് | [194504-api-332.wav](../../out/findings/F19/clips/194504-api-332.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: ¾ tablet. | none | റിപ്പോർട്ട് ടാബ്ലെറ്റ് | [194504-api-333.wav](../../out/findings/F19/clips/194504-api-333.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: 2½ ml. | none | റിപ്പോർട്ട് ഡോഗൻ | [194504-api-334.wav](../../out/findings/F19/clips/194504-api-334.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: 10⁶ IU. | none | റിപ്പോർട്ട് ടസ് ഐ യു | [194504-api-335.wav](../../out/findings/F19/clips/194504-api-335.wav) |
| N-52 | ml-IN | റിപ്പോർട്ട്: 1.73 m². | none | റിപ്പോർട്ട് ഒന്ന് പോയിൻറ്റ് ഏഴ് മൂന്ന് എം | [194504-api-336.wav](../../out/findings/F19/clips/194504-api-336.wav) |
| N-53 | mr-IN | अहवाल: ½ tablet. | none | अहवाल, टॅबलेट. | [194504-api-337.wav](../../out/findings/F19/clips/194504-api-337.wav) |
| N-53 | mr-IN | अहवाल: ¼ tablet. | none | अहवाल, टॅबलेट. | [194504-api-338.wav](../../out/findings/F19/clips/194504-api-338.wav) |
| N-53 | mr-IN | अहवाल: ¾ tablet. | none | अहवाल, टैबलेट. | [194504-api-339.wav](../../out/findings/F19/clips/194504-api-339.wav) |
| N-53 | mr-IN | अहवाल: 2½ ml. | none | अहवाल दोन एम एल | [194504-api-340.wav](../../out/findings/F19/clips/194504-api-340.wav) |
| N-53 | mr-IN | अहवाल: 10⁶ IU. | none | अहवाल दस आयु | [194504-api-341.wav](../../out/findings/F19/clips/194504-api-341.wav) |
| N-53 | mr-IN | अहवाल: 1.73 m². | none | अहवाल एक पॉईंट सात तीन एम | [194504-api-342.wav](../../out/findings/F19/clips/194504-api-342.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: ½ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [194504-api-349.wav](../../out/findings/F19/clips/194504-api-349.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: ¼ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [194504-api-350.wav](../../out/findings/F19/clips/194504-api-350.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: ¾ tablet. | none | ਰਿਪੋਰਟ ਟੈਬਲੇਟ | [194504-api-351.wav](../../out/findings/F19/clips/194504-api-351.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: 2½ ml. | none | ਰਿਪੋਰਟ ਦੋ ਐਮ ਐਲ | [194504-api-352.wav](../../out/findings/F19/clips/194504-api-352.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: 10⁶ IU. | none | ਰਿਪੋਰਟ ਦਸ ਆਈ ਯੂ। | [194504-api-353.wav](../../out/findings/F19/clips/194504-api-353.wav) |
| N-54 | pa-IN | ਰਿਪੋਰਟ: 1.73 m². | none | ਰਿਪੋਰਟ ਇੱਕ ਪੁਆਇੰਟ ਸੱਤ ਤਿੰਨ ਐਮ | [194504-api-354.wav](../../out/findings/F19/clips/194504-api-354.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: ½ tablet. | none | ରିପୋର୍ଟ ଟ୍ୟାବଲେଟ୍ | [194504-api-361.wav](../../out/findings/F19/clips/194504-api-361.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: ¼ tablet. | none | ରିପୋର୍ଟ ଟ୍ୟାବଲେଟ୍ | [194504-api-362.wav](../../out/findings/F19/clips/194504-api-362.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: ¾ tablet. | none | ରିପୋର୍ଟ ଟାବଲେଟ୍ | [194504-api-363.wav](../../out/findings/F19/clips/194504-api-363.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: 2½ ml. | none | ରିପୋର୍ଟ ଦୁଇ ଏମ୍ ଏଲ୍ | [194504-api-364.wav](../../out/findings/F19/clips/194504-api-364.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: 10⁶ IU. | none | ରିପୋର୍ଟ ଦଶ ଆଇ ୟୁ | [194504-api-365.wav](../../out/findings/F19/clips/194504-api-365.wav) |
| N-55 | od-IN | ରିପୋର୍ଟ: 1.73 m². | none | ରିପୋର୍ଟ ଏକ ପଏଣ୍ଟ ସାତ ତିନି ଏମ୍ | [194504-api-366.wav](../../out/findings/F19/clips/194504-api-366.wav) |

## F20. A true minus sign (U+2212) is silent

**Severity: Critical.** 'x = −7' is said as 'x equals seven' and '−5 × −3' as 'five times three'. The same text with a plain hyphen says 'minus'. All 11 languages, two voices (Tamil: one voice), three transcription modes.

Source runs: `skill-1798474032429-1` (2026-12-28-213712-api-live), `skill-1798474635664-1` (2026-12-28-214715-api-live), `skill-1798475698301-1` (2026-12-28-220458-api-live). Every request and reply: [F20/evidence.json](F20/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Equation: −5 × −3 = 15. | none | Equation five times three equals fifteen | [213712-api-67.wav](../../out/findings/F20/clips/213712-api-67.wav) |
| N-12 | en-IN | Equation: 12 ÷ 4 = 3. | none | Equation twelve divided by four equals three. | [213712-api-68.wav](../../out/findings/F20/clips/213712-api-68.wav) |
| N-12 | en-IN | Equation: a ≠ b. | none | Equation a not equal to b | [213712-api-69.wav](../../out/findings/F20/clips/213712-api-69.wav) |
| N-12 | en-IN | Equation: π ≈ 3.14. | none | Equation pi three point one four | [213712-api-70.wav](../../out/findings/F20/clips/213712-api-70.wav) |
| N-12 | en-IN | Equation: x ≤ −1. | none | Equation x less than or equal to one | [213712-api-71.wav](../../out/findings/F20/clips/213712-api-71.wav) |
| N-12 | en-IN | Equation: a < b < c. | none | Equation: a less than b less than c. | [213712-api-72.wav](../../out/findings/F20/clips/213712-api-72.wav) |
| N-13 | hi-IN | समीकरण: −5 × −3 = 15. | none | समीकरण पाँच टाइम्स तीन इक्वल्स पंद्रह। | [213712-api-79.wav](../../out/findings/F20/clips/213712-api-79.wav) |
| N-13 | hi-IN | समीकरण: 12 ÷ 4 = 3. | none | समीकरण बारह डिवाइडेड बाय चार इक्वल्स तीन। | [213712-api-80.wav](../../out/findings/F20/clips/213712-api-80.wav) |
| N-13 | hi-IN | समीकरण: a ≠ b. | none | समीकरण ए नॉट इक्वल टू बी। | [213712-api-81.wav](../../out/findings/F20/clips/213712-api-81.wav) |
| N-13 | hi-IN | समीकरण: π ≈ 3.14. | none | समीकरण पी आई तीन पॉइंट एक चार | [213712-api-82.wav](../../out/findings/F20/clips/213712-api-82.wav) |
| N-13 | hi-IN | समीकरण: x ≤ −1. | none | समीकरण एक्स लेस दैन ऑर इक्वल टू एक। | [213712-api-83.wav](../../out/findings/F20/clips/213712-api-83.wav) |
| N-13 | hi-IN | समीकरण: a < b < c. | none | समीकरण ओ लेस दैन बी लेस दैन सी। | [213712-api-84.wav](../../out/findings/F20/clips/213712-api-84.wav) |
| N-14 | bn-IN | সমীকরণ: −5 × −3 = 15. | none | সমীকরণ পাঁচ টাইমস তিন ইকুয়ালস পনেরো | [213712-api-85.wav](../../out/findings/F20/clips/213712-api-85.wav) |
| N-14 | bn-IN | সমীকরণ: 12 ÷ 4 = 3. | none | সমীকরণ বারো ডিভাইডেড বাই চার ইকুয়ালস তিন। | [213712-api-86.wav](../../out/findings/F20/clips/213712-api-86.wav) |
| N-14 | bn-IN | সমীকরণ: a ≠ b. | none | সমীকরণ এ নট ইকুয়াল টু বি। | [213712-api-87.wav](../../out/findings/F20/clips/213712-api-87.wav) |
| N-14 | bn-IN | সমীকরণ: π ≈ 3.14. | none | সমীকরণ পাই তিন পয়েন্ট এক চার | [213712-api-88.wav](../../out/findings/F20/clips/213712-api-88.wav) |
| N-14 | bn-IN | সমীকরণ: x ≤ −1. | none | সমীকরণ এক্স লেস দ্যান অর ইকুয়াল টু এক | [213712-api-89.wav](../../out/findings/F20/clips/213712-api-89.wav) |
| N-14 | bn-IN | সমীকরণ: a < b < c. | none | সমীকরণ আ লেস দ্যান বি লেস দ্যান সি | [213712-api-90.wav](../../out/findings/F20/clips/213712-api-90.wav) |
| N-15 | ta-IN | சமன்பாடு: −5 × −3 = 15. | none | சமன்பாடு ஐந்து டைம்ஸ் மூன்று ஈக்குவல்ஸ் பதினைந்து | [213712-api-97.wav](../../out/findings/F20/clips/213712-api-97.wav) |
| N-15 | ta-IN | சமன்பாடு: 12 ÷ 4 = 3. | none | சமன்பாடு பன்னிரெண்டு டிவைடட் பை நான்கு ஈக்குவல்ஸ் மூன்று | [213712-api-98.wav](../../out/findings/F20/clips/213712-api-98.wav) |
| N-15 | ta-IN | சமன்பாடு: a ≠ b. | none | சமன்பாடு ஏ நாட் ஈக்குவல் டு பி | [213712-api-99.wav](../../out/findings/F20/clips/213712-api-99.wav) |
| N-15 | ta-IN | சமன்பாடு: π ≈ 3.14. | none | சமன்பாடு பை மூன்று பாயிண்ட் ஒன்று நான்கு | [213712-api-100.wav](../../out/findings/F20/clips/213712-api-100.wav) |
| N-15 | ta-IN | சமன்பாடு: x ≤ −1. | none | சமன்பாடு எக்ஸ் லெஸ் தேன் ஆர் ஈக்குவல் டு ஒன்று | [213712-api-101.wav](../../out/findings/F20/clips/213712-api-101.wav) |
| N-15 | ta-IN | சமன்பாடு: a < b < c. | none | சமன்பாடு ஏ லெஸ் தேன் பி லெஸ் தேன் சி | [213712-api-102.wav](../../out/findings/F20/clips/213712-api-102.wav) |
| N-16 | te-IN | సమీకరణం: −5 × −3 = 15. | none | సమీకరణం ఐదు టైమ్స్ మూడు ఈక్వల్స్ పదిహేను | [213712-api-103.wav](../../out/findings/F20/clips/213712-api-103.wav) |
| N-16 | te-IN | సమీకరణం: 12 ÷ 4 = 3. | none | సమీకరణం పన్నెండు డివైడెడ్ బై నాలుగు ఈక్వల్స్ మూడు | [213712-api-104.wav](../../out/findings/F20/clips/213712-api-104.wav) |
| N-16 | te-IN | సమీకరణం: a ≠ b. | none | సమీకరణం ఎ నాట్ ఈక్వల్ టు బి | [213712-api-105.wav](../../out/findings/F20/clips/213712-api-105.wav) |
| N-16 | te-IN | సమీకరణం: π ≈ 3.14. | none | సమీకరణం పి మూడు పాయింట్ ఒకటి నాలుగు | [213712-api-106.wav](../../out/findings/F20/clips/213712-api-106.wav) |
| N-16 | te-IN | సమీకరణం: x ≤ −1. | none | సమీకరణం ఎక్స్ లెస్ దాన్ లేదా ఈక్వల్ టు ఒకటి | [213712-api-107.wav](../../out/findings/F20/clips/213712-api-107.wav) |
| N-16 | te-IN | సమీకరణం: a < b < c. | none | సమీకరణం ఏ లెస్ దెన్ బి లెస్ దెన్ సి | [213712-api-108.wav](../../out/findings/F20/clips/213712-api-108.wav) |
| N-17 | gu-IN | સમીકરણ: −5 × −3 = 15. | none | સમીકરણ પાંચ ટાઇમ્સ ત્રણ ઇક્વલ્સ પંદર | [213712-api-109.wav](../../out/findings/F20/clips/213712-api-109.wav) |
| N-17 | gu-IN | સમીકરણ: 12 ÷ 4 = 3. | none | સમીકરણ બાર ડિવાઈડેડ બાય ચાર ઇક્વલ્સ ત્રણ | [213712-api-110.wav](../../out/findings/F20/clips/213712-api-110.wav) |
| N-17 | gu-IN | સમીકરણ: a ≠ b. | none | સમીકરણ એ નોટ ઇક્વલ ટુ બી | [213712-api-111.wav](../../out/findings/F20/clips/213712-api-111.wav) |
| N-17 | gu-IN | સમીકરણ: π ≈ 3.14. | none | સમીકરણ પાઇ ત્રણ પોઇન્ટ એક ચાર | [213712-api-112.wav](../../out/findings/F20/clips/213712-api-112.wav) |
| N-17 | gu-IN | સમીકરણ: x ≤ −1. | none | સમીકરણ એક્સ લેસ ધેન ઓર ઇક્વલ ટુ એક | [213712-api-113.wav](../../out/findings/F20/clips/213712-api-113.wav) |
| N-17 | gu-IN | સમીકરણ: a < b < c. | none | સમીકરણ એ લેસ ધેન બી લેસ ધેન સી | [213712-api-114.wav](../../out/findings/F20/clips/213712-api-114.wav) |
| N-18 | kn-IN | ಸಮೀಕರಣ: −5 × −3 = 15. | none | ಸಮೀಕರಣ ಐದು ಟೈಮ್ಸ್ ಮೂರು ಈಕ್ವಲ್ಸ್ ಹದಿನೈದು | [213712-api-115.wav](../../out/findings/F20/clips/213712-api-115.wav) |
| N-18 | kn-IN | ಸಮೀಕರಣ: 12 ÷ 4 = 3. | none | ಸಮೀಕರಣ ಹನ್ನೆರಡು ಡಿವೈಡೆಡ್ ಬೈ ನಾಲ್ಕು ಈಕ್ವಲ್ಸ್ ಮೂರು | [213712-api-116.wav](../../out/findings/F20/clips/213712-api-116.wav) |
| N-18 | kn-IN | ಸಮೀಕರಣ: a ≠ b. | none | ಸಮೀಕರಣ ಎ ನಾಟ್ ಈಕ್ವಲ್ ಟು ಬಿ | [213712-api-117.wav](../../out/findings/F20/clips/213712-api-117.wav) |
| N-18 | kn-IN | ಸಮೀಕರಣ: π ≈ 3.14. | none | ಸಮೀಕರಣ ಪೈ ಮೂರು ಪಾಯಿಂಟ್ ಒಂದು ನಾಲ್ಕು | [213712-api-118.wav](../../out/findings/F20/clips/213712-api-118.wav) |
| N-18 | kn-IN | ಸಮೀಕರಣ: x ≤ −1. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಲೆಸ್ ದ್ಯಾನ್ ಆರ್ ಈಕ್ವಲ್ ಟು ಒಂದು | [213712-api-119.wav](../../out/findings/F20/clips/213712-api-119.wav) |
| N-18 | kn-IN | ಸಮೀಕರಣ: a < b < c. | none | ಸಮೀಕರಣ ಎ ಲೆಸ್ ದೆನ್ ಬಿ ಲೆಸ್ ದೆನ್ ಸಿ | [213712-api-120.wav](../../out/findings/F20/clips/213712-api-120.wav) |
| N-19 | ml-IN | സമവാക്യം: −5 × −3 = 15. | none | സമവാക്യം അഞ്ച് ടൈംസ് മൂന്ന് ഈക്വൽസ് പതിനഞ്ച് | [213712-api-121.wav](../../out/findings/F20/clips/213712-api-121.wav) |
| N-19 | ml-IN | സമവാക്യം: 12 ÷ 4 = 3. | none | സമവാക്യം പന്ത്രണ്ട് ഡിവൈഡഡ് ബൈ നാല് ഈക്വൽസ് മൂന്ന് | [213712-api-122.wav](../../out/findings/F20/clips/213712-api-122.wav) |
| N-19 | ml-IN | സമവാക്യം: a ≠ b. | none | സമവാക്യം എ നോട്ട് ഈക്വൽ ടു ബി | [213712-api-123.wav](../../out/findings/F20/clips/213712-api-123.wav) |
| N-19 | ml-IN | സമവാക്യം: π ≈ 3.14. | none | സമവാക്യം പൈ മൂന്ന് പോയിന്റ് ഒന്ന് നാല് | [213712-api-124.wav](../../out/findings/F20/clips/213712-api-124.wav) |
| N-19 | ml-IN | സമവാക്യം: x ≤ −1. | none | സമവാക്യം എക്സ് ലെസ് ദാൻ ഓർ ഈക്വൽ ടു ഒന്ന് | [213712-api-125.wav](../../out/findings/F20/clips/213712-api-125.wav) |
| N-19 | ml-IN | സമവാക്യം: a < b < c. | none | സമവാക്യം എ ലെസ് ദാൻ ബി ലെസ് ദാൻ സി | [213712-api-126.wav](../../out/findings/F20/clips/213712-api-126.wav) |
| N-20 | mr-IN | समीकरण: −5 × −3 = 15. | none | समीकरण पाच टाइम्स तीन इक्वल्स पंधरा | [213712-api-127.wav](../../out/findings/F20/clips/213712-api-127.wav) |
| N-20 | mr-IN | समीकरण: 12 ÷ 4 = 3. | none | समीकरण बारा डिवाइडेड बाय चार इक्वल्स तीन | [213712-api-128.wav](../../out/findings/F20/clips/213712-api-128.wav) |
| N-20 | mr-IN | समीकरण: a ≠ b. | none | समीकरण अ नॉट इक्वल टू बी | [213712-api-129.wav](../../out/findings/F20/clips/213712-api-129.wav) |
| N-20 | mr-IN | समीकरण: π ≈ 3.14. | none | समीकरण पाई तीन पॉईंट एक चार | [213712-api-130.wav](../../out/findings/F20/clips/213712-api-130.wav) |
| N-20 | mr-IN | समीकरण: x ≤ −1. | none | समीकरण एक्स लेस दॅन ऑर इक्वल टू एक | [213712-api-131.wav](../../out/findings/F20/clips/213712-api-131.wav) |
| N-20 | mr-IN | समीकरण: a < b < c. | none | समीकरण अ लेस दॅन बी लेस दॅन सी | [213712-api-132.wav](../../out/findings/F20/clips/213712-api-132.wav) |
| N-21 | pa-IN | ਸਮੀਕਰਨ: −5 × −3 = 15. | none | ਸਮੀਕਰਨ ਪੰਜ ਟਾਈਮਜ਼ ਤਿੰਨ ਇਕੁਅਲਸ ਪੰਦਰਾਂ। | [213712-api-133.wav](../../out/findings/F20/clips/213712-api-133.wav) |
| N-21 | pa-IN | ਸਮੀਕਰਨ: 12 ÷ 4 = 3. | none | ਸਮੀਕਰਨ ਬਾਰਾਂ ਡਿਵਾਈਡਡ ਬਾਏ ਚਾਰ ਇਕੁਅਲਸ ਤਿੰਨ। | [213712-api-134.wav](../../out/findings/F20/clips/213712-api-134.wav) |
| N-21 | pa-IN | ਸਮੀਕਰਨ: a ≠ b. | none | ਸਮੀਕਰਨ ਏ ਨੌਟ ਇਕੁਅਲ ਟੂ ਬੀ। | [213712-api-135.wav](../../out/findings/F20/clips/213712-api-135.wav) |
| N-21 | pa-IN | ਸਮੀਕਰਨ: π ≈ 3.14. | none | ਸਮੀਕਰਨ ਪਾਈ ਤਿੰਨ ਪੁਆਇੰਟ ਇੱਕ ਚਾਰ। | [213712-api-136.wav](../../out/findings/F20/clips/213712-api-136.wav) |
| N-21 | pa-IN | ਸਮੀਕਰਨ: x ≤ −1. | none | ਸਮੀਕਰਨ ਐਕਸ ਲੈੱਸ ਦੈਨ ਔਰ ਇਕੁਅਲ ਟੂ ਇੱਕ। | [213712-api-137.wav](../../out/findings/F20/clips/213712-api-137.wav) |
| N-21 | pa-IN | ਸਮੀਕਰਨ: a < b < c. | none | ਸਮੀਕਰਨ ਏ ਲੈੱਸ ਦੈਨ ਬੀ ਲੈੱਸ ਦੈਨ ਸੀ | [213712-api-138.wav](../../out/findings/F20/clips/213712-api-138.wav) |
| N-22 | od-IN | ସମୀକରଣ: −5 × −3 = 15. | none | ସମୀକରଣ ପାଞ୍ଚ ଟାଇମ୍ସ ତିନି ଇକ୍ୱାଲ୍ସ ପନ୍ଦର। | [213712-api-139.wav](../../out/findings/F20/clips/213712-api-139.wav) |
| N-22 | od-IN | ସମୀକରଣ: 12 ÷ 4 = 3. | none | ସମୀକରଣ ବାର ଡିଭାଇଡେଡ୍ ବାଇ ଚାରି ଇକ୍ୱାଲ୍ସ ତିନି। | [213712-api-140.wav](../../out/findings/F20/clips/213712-api-140.wav) |
| N-22 | od-IN | ସମୀକରଣ: a ≠ b. | none | ସମୀକରଣ ଏ ନଟ୍ ଇକ୍ୱାଲ୍ ଟୁ ବି | [213712-api-141.wav](../../out/findings/F20/clips/213712-api-141.wav) |
| N-22 | od-IN | ସମୀକରଣ: π ≈ 3.14. | none | ସମୀକରଣ ପାଇ ତିନି ପଏଣ୍ଟ ଏକ ଚାରି | [213712-api-142.wav](../../out/findings/F20/clips/213712-api-142.wav) |
| N-22 | od-IN | ସମୀକରଣ: x ≤ −1. | none | ସମୀକରଣ ଏକ୍ସ ଲେସ୍ ଦ୍ୟାନ୍ ଅର୍ ଇକ୍ୱାଲ୍ ଟୁ ଏକ | [213712-api-143.wav](../../out/findings/F20/clips/213712-api-143.wav) |
| N-22 | od-IN | ସମୀକରଣ: a < b < c. | none | ସମୀକରଣ ଏ ଲେସ୍ ଦ୍ୟାନ୍ ବି ଲେସ୍ ଦ୍ୟାନ୍ ସି | [213712-api-144.wav](../../out/findings/F20/clips/213712-api-144.wav) |
| N-23 | en-IN | Equation: E = mc². | none | Equation E equals M C | [214715-api-133.wav](../../out/findings/F20/clips/214715-api-133.wav) |
| N-23 | en-IN | Equation: H₂SO₄. | none | Equation H S O | [214715-api-134.wav](../../out/findings/F20/clips/214715-api-134.wav) |
| N-23 | en-IN | Equation: 9.8 m/s². | none | Equation nine point eight meter per second squared | [214715-api-135.wav](../../out/findings/F20/clips/214715-api-135.wav) |
| N-23 | en-IN | Equation: 6.02 × 10²³. | none | Equation six point zero two times ten | [214715-api-136.wav](../../out/findings/F20/clips/214715-api-136.wav) |
| N-23 | en-IN | Equation: 3/4 + 1/4 = 1. | none | Equation three by four plus one by four equals one. | [214715-api-137.wav](../../out/findings/F20/clips/214715-api-137.wav) |
| N-23 | en-IN | Equation: \|−5\| = 5. | none | Equation five equals five | [214715-api-138.wav](../../out/findings/F20/clips/214715-api-138.wav) |
| N-24 | hi-IN | समीकरण: E = mc². | none | समीकरण ई इक्वल्स एम सी। | [214715-api-145.wav](../../out/findings/F20/clips/214715-api-145.wav) |
| N-24 | hi-IN | समीकरण: H₂SO₄. | none | समीकरण एच एस ओ | [214715-api-146.wav](../../out/findings/F20/clips/214715-api-146.wav) |
| N-24 | hi-IN | समीकरण: 9.8 m/s². | none | समीकरण नौ दशमलव आठ मीटर पर सेकंड स्क्वेयर्ड। | [214715-api-147.wav](../../out/findings/F20/clips/214715-api-147.wav) |
| N-24 | hi-IN | समीकरण: 6.02 × 10²³. | none | समीकरण छः पॉइंट शून्य दो टाइम्स टेन | [214715-api-148.wav](../../out/findings/F20/clips/214715-api-148.wav) |
| N-24 | hi-IN | समीकरण: 3/4 + 1/4 = 1. | none | समीकरण तीन बाय चार प्लस एक बाय चार इक्वल्स एक। | [214715-api-149.wav](../../out/findings/F20/clips/214715-api-149.wav) |
| N-24 | hi-IN | समीकरण: \|−5\| = 5. | none | समीकरण पाँच इक्वल्स पाँच। | [214715-api-150.wav](../../out/findings/F20/clips/214715-api-150.wav) |
| N-25 | bn-IN | সমীকরণ: E = mc². | none | সমীকরণ ই ইকুয়ালস এন সি | [214715-api-151.wav](../../out/findings/F20/clips/214715-api-151.wav) |
| N-25 | bn-IN | সমীকরণ: H₂SO₄. | none | সমীকরণ এইচ এস ও | [214715-api-152.wav](../../out/findings/F20/clips/214715-api-152.wav) |
| N-25 | bn-IN | সমীকরণ: 9.8 m/s². | none | সমীকরণ নয় দশমিক আট মিটার পার সেকেন্ড স্কোয়ার। | [214715-api-153.wav](../../out/findings/F20/clips/214715-api-153.wav) |
| N-25 | bn-IN | সমীকরণ: 6.02 × 10²³. | none | সমীকরণ ছয় পয়েন্ট শূন্য দুই টাইমস টেন পয়েন্ট | [214715-api-154.wav](../../out/findings/F20/clips/214715-api-154.wav) |
| N-25 | bn-IN | সমীকরণ: 3/4 + 1/4 = 1. | none | সমীকরণ তিন বাই চার প্লাস এক বাই চার ইকুয়ালস এক | [214715-api-155.wav](../../out/findings/F20/clips/214715-api-155.wav) |
| N-25 | bn-IN | সমীকরণ: \|−5\| = 5. | none | সমীকরণ পাঁচ ইকুয়ালস পাঁচ | [214715-api-156.wav](../../out/findings/F20/clips/214715-api-156.wav) |
| N-26 | ta-IN | சமன்பாடு: E = mc². | none | சமன்பாடு ஈ ஈக்வல்ஸ் எம் சி | [214715-api-157.wav](../../out/findings/F20/clips/214715-api-157.wav) |
| N-26 | ta-IN | சமன்பாடு: H₂SO₄. | none | சமன்பாடு எச்எஸ்ஓ. | [214715-api-158.wav](../../out/findings/F20/clips/214715-api-158.wav) |
| N-26 | ta-IN | சமன்பாடு: 9.8 m/s². | none | சமன்பாடு ஒன்பது புள்ளி எட்டு மீட்டர் பர் செகண்ட் ஸ்கொயர்டு | [214715-api-159.wav](../../out/findings/F20/clips/214715-api-159.wav) |
| N-26 | ta-IN | சமன்பாடு: 6.02 × 10²³. | none | சமன்பாடு ஆறு பாயிண்ட் பூஜ்ஜியம் இரண்டு டைம்ஸ் டெக் | [214715-api-160.wav](../../out/findings/F20/clips/214715-api-160.wav) |
| N-26 | ta-IN | சமன்பாடு: 3/4 + 1/4 = 1. | none | சமன்பாடு மூன்று பை நான்கு பிளஸ் ஒன்று பை நான்கு ஈக்குவல்ஸ் ஒன்று | [214715-api-161.wav](../../out/findings/F20/clips/214715-api-161.wav) |
| N-26 | ta-IN | சமன்பாடு: \|−5\| = 5. | none | சமன்பாடு ஐந்து ஈக்குவல்ஸ் ஐந்து | [214715-api-162.wav](../../out/findings/F20/clips/214715-api-162.wav) |
| N-27 | te-IN | సమీకరణం: E = mc². | none | సమీకరణం ఈ ఈక్వల్స్ ఎం సి | [214715-api-169.wav](../../out/findings/F20/clips/214715-api-169.wav) |
| N-27 | te-IN | సమీకరణం: H₂SO₄. | none | సమీకరణం హెచ్ ఎస్ ఓ | [214715-api-170.wav](../../out/findings/F20/clips/214715-api-170.wav) |
| N-27 | te-IN | సమీకరణం: 9.8 m/s². | none | సమీకరణం తొమ్మిది దశాంశం ఎనిమిది మీటర్ పర్ సెకండ్ స్క్వేర్డ్ | [214715-api-171.wav](../../out/findings/F20/clips/214715-api-171.wav) |
| N-27 | te-IN | సమీకరణం: 6.02 × 10²³. | none | సమీకరణం ఆరు పాయింట్ సున్నా రెండు టైమ్స్ | [214715-api-172.wav](../../out/findings/F20/clips/214715-api-172.wav) |
| N-27 | te-IN | సమీకరణం: 3/4 + 1/4 = 1. | none | సమీకరణం మూడు బై నాలుగు ప్లస్ ఒకటి బై నాలుగు ఈక్వల్స్ ఒకటి | [214715-api-173.wav](../../out/findings/F20/clips/214715-api-173.wav) |
| N-27 | te-IN | సమీకరణం: \|−5\| = 5. | none | సమీకరణం ఐదు ఈక్వల్స్ ఐదు | [214715-api-174.wav](../../out/findings/F20/clips/214715-api-174.wav) |
| N-28 | gu-IN | સમીકરણ: E = mc². | none | સમીકરણ ઈ ઇક્વલ્સ એમ સી | [214715-api-175.wav](../../out/findings/F20/clips/214715-api-175.wav) |
| N-28 | gu-IN | સમીકરણ: H₂SO₄. | none | સમીકરણ એચ એસ ઓ | [214715-api-176.wav](../../out/findings/F20/clips/214715-api-176.wav) |
| N-28 | gu-IN | સમીકરણ: 9.8 m/s². | none | સમીકરણ નવ દશાંશ આઠ મીટર પર સેકન્ડ સ્ક્વેડ | [214715-api-177.wav](../../out/findings/F20/clips/214715-api-177.wav) |
| N-28 | gu-IN | સમીકરણ: 6.02 × 10²³. | none | સમીકરણ છ પોઇન્ટ શૂન્ય બે ટાઇમ્સ ડ | [214715-api-178.wav](../../out/findings/F20/clips/214715-api-178.wav) |
| N-28 | gu-IN | સમીકરણ: 3/4 + 1/4 = 1. | none | સમીકરણ ત્રણ બાય ચાર પ્લસ એક બાય ચાર ઇક્વલ્સ એક | [214715-api-179.wav](../../out/findings/F20/clips/214715-api-179.wav) |
| N-28 | gu-IN | સમીકરણ: \|−5\| = 5. | none | સમીકરણ પાંચ ઇક્વલ્સ પાંચ | [214715-api-180.wav](../../out/findings/F20/clips/214715-api-180.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: E = mc². | none | ಸಮೀಕರಣ ಇ ಈಕ್ವಲ್ಸ್ ಎಂ ಸಿ | [214715-api-181.wav](../../out/findings/F20/clips/214715-api-181.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: H₂SO₄. | none | ಸಮೀಕರಣಾ ಎಚ್ ಎಸ್ ಓ | [214715-api-182.wav](../../out/findings/F20/clips/214715-api-182.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 9.8 m/s². | none | ಸಮೀಕರಣ ಒಂಬತ್ತು ದಶಾಂಶ ಎಂಟು ಮೀಟರ್ ಪರ್ ಸೆಕೆಂಡ್ ಸ್ಕ್ವೇರ್ | [214715-api-183.wav](../../out/findings/F20/clips/214715-api-183.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 6.02 × 10²³. | none | ಸಮೀಕರಣ ಆರು ಪಾಯಿಂಟ್ ಸೊನ್ನೆ ಎರಡು ಟೈಮ್ಸ್ ಟೆನ್ | [214715-api-184.wav](../../out/findings/F20/clips/214715-api-184.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 3/4 + 1/4 = 1. | none | ಸಮೀಕರಣ ಮೂರು ಬೈ ನಾಲ್ಕು ಪ್ಲಸ್ ಒಂದು ಬೈ ನಾಲ್ಕು ಈಕ್ವಲ್ಸ್ ಒಂದು | [214715-api-185.wav](../../out/findings/F20/clips/214715-api-185.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: \|−5\| = 5. | none | ಸಮೀಕರಣ ಐದು ಈಕ್ವಲ್ಸ್ ಐದು | [214715-api-186.wav](../../out/findings/F20/clips/214715-api-186.wav) |
| N-30 | ml-IN | സമവാക്യം: E = mc². | none | സമവാക്യം ഇ ഈക്വൽസ് എം സി | [214715-api-187.wav](../../out/findings/F20/clips/214715-api-187.wav) |
| N-30 | ml-IN | സമവാക്യം: H₂SO₄. | none | സമവാക്യം എച്ച് എസ് ഓ | [214715-api-188.wav](../../out/findings/F20/clips/214715-api-188.wav) |
| N-30 | ml-IN | സമവാക്യം: 9.8 m/s². | none | സമവാക്യം ഒമ്പത് ദശാംശം എട്ട് മീറ്റർ പെർ സെക്കൻഡ് സ്ക്വയർ | [214715-api-189.wav](../../out/findings/F20/clips/214715-api-189.wav) |
| N-30 | ml-IN | സമവാക്യം: 6.02 × 10²³. | none | സമവാക്യം ആറ് പോയിന്റ് പൂജ്യം രണ്ട് ടൈംസ് | [214715-api-190.wav](../../out/findings/F20/clips/214715-api-190.wav) |
| N-30 | ml-IN | സമവാക്യം: 3/4 + 1/4 = 1. | none | സമവാക്യം മൂന്ന് ബൈ നാല് പ്ലസ് ഒന്ന് ബൈ നാല് ഈക്വൽസ് ഒന്ന് | [214715-api-191.wav](../../out/findings/F20/clips/214715-api-191.wav) |
| N-30 | ml-IN | സമവാക്യം: \|−5\| = 5. | none | സമവാക്യം അഞ്ച് ഈക്വൽസ് അഞ്ച് | [214715-api-192.wav](../../out/findings/F20/clips/214715-api-192.wav) |
| N-31 | mr-IN | समीकरण: E = mc². | none | समीकरण ई इक्वल्स एम सी | [214715-api-193.wav](../../out/findings/F20/clips/214715-api-193.wav) |
| N-31 | mr-IN | समीकरण: H₂SO₄. | none | समीकरण एच एस ओ | [214715-api-194.wav](../../out/findings/F20/clips/214715-api-194.wav) |
| N-31 | mr-IN | समीकरण: 9.8 m/s². | none | समीकरण नऊ दशांश आठ मीटर पर सेकंड स्क्वेअर्ड | [214715-api-195.wav](../../out/findings/F20/clips/214715-api-195.wav) |
| N-31 | mr-IN | समीकरण: 6.02 × 10²³. | none | समीकरण सहा पॉईंट शून्य दोन टाइम्स टेन | [214715-api-196.wav](../../out/findings/F20/clips/214715-api-196.wav) |
| N-31 | mr-IN | समीकरण: 3/4 + 1/4 = 1. | none | समीकरण तीन बाय चार प्लस एक बाय चार इक्वल्स एक | [214715-api-197.wav](../../out/findings/F20/clips/214715-api-197.wav) |
| N-31 | mr-IN | समीकरण: \|−5\| = 5. | none | समीकरण पाच इक्वल्स पाच | [214715-api-198.wav](../../out/findings/F20/clips/214715-api-198.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: E = mc². | none | ਸਮੀਕਰਨ ਈ ਇਕੁਅਲਜ਼ ਐਮ ਸੀ | [214715-api-199.wav](../../out/findings/F20/clips/214715-api-199.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: H₂SO₄. | none | ਸਮੀਕਰਨ ਐਚ ਐਸ ਓ | [214715-api-200.wav](../../out/findings/F20/clips/214715-api-200.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 9.8 m/s². | none | ਸਮੀਕਰਨ ਨੌਂ ਦਸ਼ਮਲਵ ਅੱਠ ਮੀਟਰ ਪਰ ਸੈਕਿੰਡ ਸਕੁਐਡ। | [214715-api-201.wav](../../out/findings/F20/clips/214715-api-201.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 6.02 × 10²³. | none | ਸਮੀਕਰਨ ਛੇ ਪੁਆਇੰਟ ਸਿਫ਼ਰ ਦੋ ਟਾਈਮਜ਼ ਟੈਨ | [214715-api-202.wav](../../out/findings/F20/clips/214715-api-202.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 3/4 + 1/4 = 1. | none | ਸਮੀਕਰਨ ਤਿੰਨ ਬਾਈ ਚਾਰ ਪਲੱਸ ਇੱਕ ਬਾਈ ਚਾਰ ਇਕੁਅਲਸ ਇੱਕ। | [214715-api-203.wav](../../out/findings/F20/clips/214715-api-203.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: \|−5\| = 5. | none | ਸਮੀਕਰਨ ਪੰਜ ਇਕੁਅਲਸ ਪੰਜ। | [214715-api-204.wav](../../out/findings/F20/clips/214715-api-204.wav) |
| N-33 | od-IN | ସମୀକରଣ: E = mc². | none | ସମୀକରଣ ଇ ଇକ୍ୱାଲ୍ସ ଏମ୍ ସି | [214715-api-205.wav](../../out/findings/F20/clips/214715-api-205.wav) |
| N-33 | od-IN | ସମୀକରଣ: H₂SO₄. | none | ସମିକରଣ ଏଚ୍ ଏସ୍ ଓ | [214715-api-206.wav](../../out/findings/F20/clips/214715-api-206.wav) |
| N-33 | od-IN | ସମୀକରଣ: 9.8 m/s². | none | ସମୀକରଣ ନଅ ଦଶମିକ ଆଠ ମିଟର ପର୍ ସେକେଣ୍ଡ ସ୍କୋୟାର୍ଡ | [214715-api-207.wav](../../out/findings/F20/clips/214715-api-207.wav) |
| N-33 | od-IN | ସମୀକରଣ: 6.02 × 10²³. | none | ସମୀକରଣ ଛଅ ପଏଣ୍ଟ ଶୂନ ଦୁଇ ଟାଇମ୍ସ | [214715-api-208.wav](../../out/findings/F20/clips/214715-api-208.wav) |
| N-33 | od-IN | ସମୀକରଣ: 3/4 + 1/4 = 1. | none | ସମୀକରଣ ତିନି ବାଇ ଚାରି ପ୍ଲସ୍ ଏକ ବାଇ ଚାରି ଇକ୍ୱାଲ୍ସ ଏକ | [214715-api-209.wav](../../out/findings/F20/clips/214715-api-209.wav) |
| N-33 | od-IN | ସମୀକରଣ: \|−5\| = 5. | none | ସମୀକରଣ ପାଞ୍ଚ ଇକ୍ୱାଲ୍ସ ପାଞ୍ଚ | [214715-api-210.wav](../../out/findings/F20/clips/214715-api-210.wav) |
| N-34 | en-IN | Equation: (a+b)². | none | Equation A plus B | [214715-api-217.wav](../../out/findings/F20/clips/214715-api-217.wav) |
| N-34 | en-IN | Equation: x = 5 ± 0.2. | none | Equation x equals five plus or minus zero point two | [214715-api-218.wav](../../out/findings/F20/clips/214715-api-218.wav) |
| N-34 | en-IN | Equation: ∫ x dx. | none | Equation integral x d x | [214715-api-219.wav](../../out/findings/F20/clips/214715-api-219.wav) |
| N-34 | en-IN | Equation: Σ n = 55. | none | Equation sigma n equals fifty five | [214715-api-220.wav](../../out/findings/F20/clips/214715-api-220.wav) |
| N-34 | en-IN | Equation: x → ∞. | none | Equation X gives infinity. | [214715-api-221.wav](../../out/findings/F20/clips/214715-api-221.wav) |
| N-34 | en-IN | Equation: ∴ x = −7. | none | Equation x equals seven | [214715-api-222.wav](../../out/findings/F20/clips/214715-api-222.wav) |
| N-35 | hi-IN | समीकरण: (a+b)². | none | समीकरण ए प्लस पी | [214715-api-229.wav](../../out/findings/F20/clips/214715-api-229.wav) |
| N-35 | hi-IN | समीकरण: x = 5 ± 0.2. | none | समीकरण एक्स इक्वल्स पाँच प्लस और माइनस शून्य पॉइंट दो। | [214715-api-230.wav](../../out/findings/F20/clips/214715-api-230.wav) |
| N-35 | hi-IN | समीकरण: ∫ x dx. | none | समीकरण इंटीग्रल एक्स डी एक्स | [214715-api-231.wav](../../out/findings/F20/clips/214715-api-231.wav) |
| N-35 | hi-IN | समीकरण: Σ n = 55. | none | समीकरण सिग्मा एन इक्वल्स पचपन। | [214715-api-232.wav](../../out/findings/F20/clips/214715-api-232.wav) |
| N-35 | hi-IN | समीकरण: x → ∞. | none | समीकरण एक्स गिव्स इन्फिनिटी। | [214715-api-233.wav](../../out/findings/F20/clips/214715-api-233.wav) |
| N-35 | hi-IN | समीकरण: ∴ x = −7. | none | समीकरण एक्स इक्वल सात। | [214715-api-234.wav](../../out/findings/F20/clips/214715-api-234.wav) |
| N-36 | bn-IN | সমীকরণ: (a+b)². | none | সমীকরণ এ প্লাস বি | [214715-api-235.wav](../../out/findings/F20/clips/214715-api-235.wav) |
| N-36 | bn-IN | সমীকরণ: x = 5 ± 0.2. | none | সমীকরণ এক্স ইকুয়ালস পাঁচ প্লাস অর মাইনাস শূন্য পয়েন্ট দুই | [214715-api-236.wav](../../out/findings/F20/clips/214715-api-236.wav) |
| N-36 | bn-IN | সমীকরণ: ∫ x dx. | none | সমীকরণ ইন্টিগ্রেল এক্স ডি এক্স | [214715-api-237.wav](../../out/findings/F20/clips/214715-api-237.wav) |
| N-36 | bn-IN | সমীকরণ: Σ n = 55. | none | সমীকরণ সিগমা এন ইকুয়ালস পঞ্চান্ন | [214715-api-238.wav](../../out/findings/F20/clips/214715-api-238.wav) |
| N-36 | bn-IN | সমীকরণ: x → ∞. | none | সমীকরণ এক্স গিভস ইনফিনিটি। | [214715-api-239.wav](../../out/findings/F20/clips/214715-api-239.wav) |
| N-36 | bn-IN | সমীকরণ: ∴ x = −7. | none | সমীকরণ এক্স ইকুয়ালস সাত। | [214715-api-240.wav](../../out/findings/F20/clips/214715-api-240.wav) |
| N-37 | ta-IN | சமன்பாடு: (a+b)². | none | சமன்பாடு ஏ ப்ளஸ் பி | [214715-api-241.wav](../../out/findings/F20/clips/214715-api-241.wav) |
| N-37 | ta-IN | சமன்பாடு: x = 5 ± 0.2. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஐந்து பிளஸ் ஆர் மைனஸ் பூஜ்ஜியம் பாயிண்ட் இரண்டு | [214715-api-242.wav](../../out/findings/F20/clips/214715-api-242.wav) |
| N-37 | ta-IN | சமன்பாடு: ∫ x dx. | none | சமன்பாடு இன்டிகிரல் எக்ஸ் டி எக்ஸ் | [214715-api-243.wav](../../out/findings/F20/clips/214715-api-243.wav) |
| N-37 | ta-IN | சமன்பாடு: Σ n = 55. | none | சமன்பாடு சிக்மா என் ஈக்குவல்ஸ் ஐம்பத்து ஐந்து | [214715-api-244.wav](../../out/findings/F20/clips/214715-api-244.wav) |
| N-37 | ta-IN | சமன்பாடு: x → ∞. | none | சமன்பாடு எக்ஸ் கிவ்ஸ் இன்ஃபினிட்டி | [214715-api-245.wav](../../out/findings/F20/clips/214715-api-245.wav) |
| N-37 | ta-IN | சமன்பாடு: ∴ x = −7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஏழு | [214715-api-246.wav](../../out/findings/F20/clips/214715-api-246.wav) |
| N-38 | te-IN | సమీకరణం: (a+b)². | none | సమీకరణం ఏ ప్లస్ బి | [214715-api-247.wav](../../out/findings/F20/clips/214715-api-247.wav) |
| N-38 | te-IN | సమీకరణం: x = 5 ± 0.2. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఐదు ప్లస్ లేదా మైనస్ సున్నా పాయింట్ రెండు | [214715-api-248.wav](../../out/findings/F20/clips/214715-api-248.wav) |
| N-38 | te-IN | సమీకరణం: ∫ x dx. | none | సమీకరణం ఇంటెగ్రల్ ఎక్స్ డి ఎక్స్ | [214715-api-249.wav](../../out/findings/F20/clips/214715-api-249.wav) |
| N-38 | te-IN | సమీకరణం: Σ n = 55. | none | సమీకరణం సిగ్మా ఎన్ ఈక్వల్స్ యాభై ఐదు | [214715-api-250.wav](../../out/findings/F20/clips/214715-api-250.wav) |
| N-38 | te-IN | సమీకరణం: x → ∞. | none | సమీకరణం ఎక్స్ గివ్స్ ఇన్ఫినిటీ | [214715-api-251.wav](../../out/findings/F20/clips/214715-api-251.wav) |
| N-38 | te-IN | సమీకరణం: ∴ x = −7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఏడు | [214715-api-252.wav](../../out/findings/F20/clips/214715-api-252.wav) |
| N-39 | gu-IN | સમીકરણ: (a+b)². | none | સમીકરણ એ પ્લસ બી | [214715-api-253.wav](../../out/findings/F20/clips/214715-api-253.wav) |
| N-39 | gu-IN | સમીકરણ: x = 5 ± 0.2. | none | સમીકરણ એક્સ ઇક્વલ્સ પાંચ પ્લસ ઓર માઇનસ શૂન્ય પોઇન્ટ બે | [214715-api-254.wav](../../out/findings/F20/clips/214715-api-254.wav) |
| N-39 | gu-IN | સમીકરણ: ∫ x dx. | none | સમીકરણ ઇન્ટીગ્રલ એક્સ ડી એક્સ | [214715-api-255.wav](../../out/findings/F20/clips/214715-api-255.wav) |
| N-39 | gu-IN | સમીકરણ: Σ n = 55. | none | સમીકરણ સિગ્મા એન ઇક્વલ્સ પંચાવન | [214715-api-256.wav](../../out/findings/F20/clips/214715-api-256.wav) |
| N-39 | gu-IN | સમીકરણ: x → ∞. | none | સમીકરણ એક્સ ગિવ્સ ઇન્ફિનિટી | [214715-api-257.wav](../../out/findings/F20/clips/214715-api-257.wav) |
| N-39 | gu-IN | સમીકરણ: ∴ x = −7. | none | સમીકરણ એક્સ ઇક્વલ્સ સાત | [214715-api-258.wav](../../out/findings/F20/clips/214715-api-258.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: (a+b)². | none | ಸಮೀಕರಣ ಎ ಪ್ಲಸ್ ಬಿ | [214715-api-259.wav](../../out/findings/F20/clips/214715-api-259.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: x = 5 ± 0.2. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಐದು ಪ್ಲಸ್ ಆರ್ ಮೈನಸ್ ಸೊನ್ನೆ ಪಾಯಿಂಟ್ ಎರಡು | [214715-api-260.wav](../../out/findings/F20/clips/214715-api-260.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: ∫ x dx. | none | ಸಮೀಕರಣ ಇಂಟಿಗ್ರಲ್ ಎಕ್ಸ್ ಡಿ ಎಕ್ಸ್ | [214715-api-261.wav](../../out/findings/F20/clips/214715-api-261.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: Σ n = 55. | none | ಸಮೀಕರಣ ಸಿಗ್ಮಾ ಎನ್ ಈಕ್ವಲ್ಸ್ ಐವತ್ತೈದು | [214715-api-262.wav](../../out/findings/F20/clips/214715-api-262.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: x → ∞. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಗಿವ್ಸ್ ಇನ್ಫಿನಿಟಿ | [214715-api-263.wav](../../out/findings/F20/clips/214715-api-263.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: ∴ x = −7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಏಳು | [214715-api-264.wav](../../out/findings/F20/clips/214715-api-264.wav) |
| N-41 | ml-IN | സമവാക്യം: (a+b)². | none | സമവാക്യം എ പ്ലസ് ബി | [214715-api-265.wav](../../out/findings/F20/clips/214715-api-265.wav) |
| N-41 | ml-IN | സമവാക്യം: x = 5 ± 0.2. | none | സമവാക്യം എക്സ് ഈക്വൽസ് അഞ്ച് പ്ലസ് ഓർ മൈനസ് പൂജ്യം പോയിൻ്റ് രണ്ട് | [214715-api-266.wav](../../out/findings/F20/clips/214715-api-266.wav) |
| N-41 | ml-IN | സമവാക്യം: ∫ x dx. | none | സമവാക്യം ഇന്റഗ്രൽ എക്സ് ഡി എക്സ് | [214715-api-267.wav](../../out/findings/F20/clips/214715-api-267.wav) |
| N-41 | ml-IN | സമവാക്യം: Σ n = 55. | none | സമവാക്യം സിഗ്മ എൻ ഈക്വൽസ് അമ്പത്തിയഞ്ച് | [214715-api-268.wav](../../out/findings/F20/clips/214715-api-268.wav) |
| N-41 | ml-IN | സമവാക്യം: x → ∞. | none | സമവാക്യം എക്സ് ഗിവ്സ് ഇൻഫിനിറ്റി | [214715-api-269.wav](../../out/findings/F20/clips/214715-api-269.wav) |
| N-41 | ml-IN | സമവാക്യം: ∴ x = −7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് ഏഴ് | [214715-api-270.wav](../../out/findings/F20/clips/214715-api-270.wav) |
| N-42 | mr-IN | समीकरण: (a+b)². | none | समीकरण ए प्लस बी | [214715-api-271.wav](../../out/findings/F20/clips/214715-api-271.wav) |
| N-42 | mr-IN | समीकरण: x = 5 ± 0.2. | none | समीकरण एक्स इक्वल्स पाच प्लस ऑर मायनस शून्य पॉईंट दोन | [214715-api-272.wav](../../out/findings/F20/clips/214715-api-272.wav) |
| N-42 | mr-IN | समीकरण: ∫ x dx. | none | समीकरण इंटिग्रल एक्स डी एक्स | [214715-api-273.wav](../../out/findings/F20/clips/214715-api-273.wav) |
| N-42 | mr-IN | समीकरण: Σ n = 55. | none | समीकरण सिग्मा एन इक्वल्स पंचावन्न | [214715-api-274.wav](../../out/findings/F20/clips/214715-api-274.wav) |
| N-42 | mr-IN | समीकरण: x → ∞. | none | समीकरण एक्स गिव्स इन्फिनिटी | [214715-api-275.wav](../../out/findings/F20/clips/214715-api-275.wav) |
| N-42 | mr-IN | समीकरण: ∴ x = −7. | none | समीकरण एक्स इक्वल्स सात | [214715-api-276.wav](../../out/findings/F20/clips/214715-api-276.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: (a+b)². | none | ਸਮੀਕਰਨ ਏ ਪਲੱਸ ਬੀ | [214715-api-277.wav](../../out/findings/F20/clips/214715-api-277.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: x = 5 ± 0.2. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਪੰਜ ਪਲੱਸ ਔਰ ਮਾਈਨਸ ਸਿਫ਼ਰ ਪੁਆਇੰਟ ਦੋ। | [214715-api-278.wav](../../out/findings/F20/clips/214715-api-278.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: ∫ x dx. | none | ਸਮੀਕਰਨ ਇੰਟੈਗਰਲ ਐਕਸ ਡੀ ਐਕਸ | [214715-api-279.wav](../../out/findings/F20/clips/214715-api-279.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: Σ n = 55. | none | ਸਮੀਕਰਨ ਸਿਗਮਾ ਐਨ ਇਕੁਅਲਸ ਪਚਵੰਜਾ। | [214715-api-280.wav](../../out/findings/F20/clips/214715-api-280.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: x → ∞. | none | ਸਮੀਕਰਨ ਐਕਸ ਗਿਵਸ ਇਨਫਿਨਿਟੀ। | [214715-api-281.wav](../../out/findings/F20/clips/214715-api-281.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: ∴ x = −7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਸੱਤ। | [214715-api-282.wav](../../out/findings/F20/clips/214715-api-282.wav) |
| N-44 | od-IN | ସମୀକରଣ: (a+b)². | none | ସମୀକରଣ ଏ ପ୍ଲସ୍ ବି | [214715-api-283.wav](../../out/findings/F20/clips/214715-api-283.wav) |
| N-44 | od-IN | ସମୀକରଣ: x = 5 ± 0.2. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ପାଞ୍ଚ ପ୍ଲସ୍ ଅର୍ ମାଇନସ୍ ଶୂନ୍ୟ ପଏଣ୍ଟ ଦୁଇ। | [214715-api-284.wav](../../out/findings/F20/clips/214715-api-284.wav) |
| N-44 | od-IN | ସମୀକରଣ: ∫ x dx. | none | ସମୀକରଣ ଇଣ୍ଟିଗ୍ରାଲ୍ ଏକ୍ସ ଡି ଏକ୍ସ | [214715-api-285.wav](../../out/findings/F20/clips/214715-api-285.wav) |
| N-44 | od-IN | ସମୀକରଣ: Σ n = 55. | none | ସମୀକରଣ ସିଗ୍ମା ଏନ୍ ଇକ୍ୱାଲ୍ସ ପଞ୍ଚାବନ | [214715-api-286.wav](../../out/findings/F20/clips/214715-api-286.wav) |
| N-44 | od-IN | ସମୀକରଣ: x → ∞. | none | ସମୀକରଣ ଏକ୍ସ ଗିଭ୍ସ ଇନଫିନିଟି | [214715-api-287.wav](../../out/findings/F20/clips/214715-api-287.wav) |
| N-44 | od-IN | ସମୀକରଣ: ∴ x = −7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ସାତ | [214715-api-288.wav](../../out/findings/F20/clips/214715-api-288.wav) |
| N-56 | en-IN | Equation: −5 × −3 = 15. | none | Equation five times three equals fifteen | [214715-api-355.wav](../../out/findings/F20/clips/214715-api-355.wav) |
| N-56 | en-IN | Equation: 12 ÷ 4 = 3. | none | Equation twelve divided by four equals three. | [214715-api-356.wav](../../out/findings/F20/clips/214715-api-356.wav) |
| N-56 | en-IN | Equation: a ≠ b. | none | Equation A not equal to B. | [214715-api-357.wav](../../out/findings/F20/clips/214715-api-357.wav) |
| N-56 | en-IN | Equation: π ≈ 3.14. | none | Equation pi three point one four | [214715-api-358.wav](../../out/findings/F20/clips/214715-api-358.wav) |
| N-56 | en-IN | Equation: x ≤ −1. | none | Equation x less than or equal to one | [214715-api-359.wav](../../out/findings/F20/clips/214715-api-359.wav) |
| N-56 | en-IN | Equation: a < b < c. | none | Equation: A less than B less than C. | [214715-api-360.wav](../../out/findings/F20/clips/214715-api-360.wav) |
| N-57 | hi-IN | समीकरण: −5 × −3 = 15. | none | समीकरण पाँच टाइम्स तीन इक्वल्स पंद्रह। | [214715-api-361.wav](../../out/findings/F20/clips/214715-api-361.wav) |
| N-57 | hi-IN | समीकरण: 12 ÷ 4 = 3. | none | समीकरण बारह डिवाइडेड बाय चार इक्वल्स तीन। | [214715-api-362.wav](../../out/findings/F20/clips/214715-api-362.wav) |
| N-57 | hi-IN | समीकरण: a ≠ b. | none | समीकरण ए नॉट इक्वल टू बी। | [214715-api-363.wav](../../out/findings/F20/clips/214715-api-363.wav) |
| N-57 | hi-IN | समीकरण: π ≈ 3.14. | none | समीकरण पी आई तीन पॉइंट एक चार | [214715-api-364.wav](../../out/findings/F20/clips/214715-api-364.wav) |
| N-57 | hi-IN | समीकरण: x ≤ −1. | none | समीकरण एक्स लेस देन ऑर इक्वल टू एक। | [214715-api-365.wav](../../out/findings/F20/clips/214715-api-365.wav) |
| N-57 | hi-IN | समीकरण: a < b < c. | none | समीकरण ए लेस देन बी लेस देन सी। | [214715-api-366.wav](../../out/findings/F20/clips/214715-api-366.wav) |
| N-58 | bn-IN | সমীকরণ: −5 × −3 = 15. | none | সমীকরণ পাঁচ টাইমস তিন ইকুয়ালস পনেরো। | [214715-api-367.wav](../../out/findings/F20/clips/214715-api-367.wav) |
| N-58 | bn-IN | সমীকরণ: 12 ÷ 4 = 3. | none | সমীকরণ বারো ডিভাইডেড বাই চার ইকুয়ালস তিন। | [214715-api-368.wav](../../out/findings/F20/clips/214715-api-368.wav) |
| N-58 | bn-IN | সমীকরণ: a ≠ b. | none | সমীকরণ এ নট ইকুয়াল টু বি | [214715-api-369.wav](../../out/findings/F20/clips/214715-api-369.wav) |
| N-58 | bn-IN | সমীকরণ: π ≈ 3.14. | none | সমীকরণ পাই তিন পয়েন্ট এক চার। | [214715-api-370.wav](../../out/findings/F20/clips/214715-api-370.wav) |
| N-58 | bn-IN | সমীকরণ: x ≤ −1. | none | সমীকরণ এক্স লেস দ্যান অর ইকুয়াল টু এক। | [214715-api-371.wav](../../out/findings/F20/clips/214715-api-371.wav) |
| N-58 | bn-IN | সমীকরণ: a < b < c. | none | সমীকরণ এ লেস দ্যান বি লেস দ্যান সি | [214715-api-372.wav](../../out/findings/F20/clips/214715-api-372.wav) |
| N-59 | ta-IN | சமன்பாடு: −5 × −3 = 15. | none | சமன்பாடு ஐந்து டைம்ஸ் மூன்று ஈக்குவல்ஸ் பதினைந்து | [214715-api-379.wav](../../out/findings/F20/clips/214715-api-379.wav) |
| N-59 | ta-IN | சமன்பாடு: 12 ÷ 4 = 3. | none | சமன்பாடு பன்னிரெண்டு டிவைடட் பை நான்கு ஈக்குவல்ஸ் மூன்று | [214715-api-380.wav](../../out/findings/F20/clips/214715-api-380.wav) |
| N-59 | ta-IN | சமன்பாடு: a ≠ b. | none | சமன்பாடு ஏ நாட் ஈக்குவல் டு பி | [214715-api-381.wav](../../out/findings/F20/clips/214715-api-381.wav) |
| N-59 | ta-IN | சமன்பாடு: π ≈ 3.14. | none | சமன்பாடு பாய் மூன்று பாயிண்ட் ஒன்று நான்கு | [214715-api-382.wav](../../out/findings/F20/clips/214715-api-382.wav) |
| N-59 | ta-IN | சமன்பாடு: x ≤ −1. | none | சமன்பாடு எக்ஸ் லெஸ் தேன் ஓர் ஈக்குவல் டு ஒன்று | [214715-api-383.wav](../../out/findings/F20/clips/214715-api-383.wav) |
| N-59 | ta-IN | சமன்பாடு: a < b < c. | none | சமன்பாடு அ லெஸ் தேன் பி லெஸ் தேன் சி | [214715-api-384.wav](../../out/findings/F20/clips/214715-api-384.wav) |
| N-60 | te-IN | సమీకరణం: −5 × −3 = 15. | none | సమీకరణం ఐదు టైమ్స్ మూడు ఈక్వల్స్ పదిహేను | [214715-api-385.wav](../../out/findings/F20/clips/214715-api-385.wav) |
| N-60 | te-IN | సమీకరణం: 12 ÷ 4 = 3. | none | సమీకరణం పన్నెండు డివైడెడ్ బై నాలుగు ఈక్వల్స్ మూడు | [214715-api-386.wav](../../out/findings/F20/clips/214715-api-386.wav) |
| N-60 | te-IN | సమీకరణం: a ≠ b. | none | సమీకరణం ఏ నాట్ ఈక్వల్ టు బి | [214715-api-387.wav](../../out/findings/F20/clips/214715-api-387.wav) |
| N-60 | te-IN | సమీకరణం: π ≈ 3.14. | none | సమీకరణం పై మూడు పాయింట్ ఒకటి నాలుగు | [214715-api-388.wav](../../out/findings/F20/clips/214715-api-388.wav) |
| N-60 | te-IN | సమీకరణం: x ≤ −1. | none | సమీకరణం ఎక్స్ లెస్ దెన్ లేదా ఈక్వల్ టు ఒకటి | [214715-api-389.wav](../../out/findings/F20/clips/214715-api-389.wav) |
| N-60 | te-IN | సమీకరణం: a < b < c. | none | సమీకరణం ఏ లెస్ దెన్ బి లెస్ దెన్ సి | [214715-api-390.wav](../../out/findings/F20/clips/214715-api-390.wav) |
| N-61 | gu-IN | સમીકરણ: −5 × −3 = 15. | none | સમીકરણ પાંચ ટાઇમ્સ ત્રણ ઇક્વલ્સ પંદર | [214715-api-391.wav](../../out/findings/F20/clips/214715-api-391.wav) |
| N-61 | gu-IN | સમીકરણ: 12 ÷ 4 = 3. | none | સમીકરણ બાર ડિવાઈડેડ બાય ચાર ઇક્વલ્સ ત્રણ | [214715-api-392.wav](../../out/findings/F20/clips/214715-api-392.wav) |
| N-61 | gu-IN | સમીકરણ: a ≠ b. | none | સમીકરણ એ નોટ ઇક્વલ ટુ બી | [214715-api-393.wav](../../out/findings/F20/clips/214715-api-393.wav) |
| N-61 | gu-IN | સમીકરણ: π ≈ 3.14. | none | સમીકરણ પાય ત્રણ પોઇન્ટ એક ચાર | [214715-api-394.wav](../../out/findings/F20/clips/214715-api-394.wav) |
| N-61 | gu-IN | સમીકરણ: x ≤ −1. | none | સમીકરણ એક્સ લેસ ધેન ઓર ઇક્વલ ટુ એક | [214715-api-395.wav](../../out/findings/F20/clips/214715-api-395.wav) |
| N-61 | gu-IN | સમીકરણ: a < b < c. | none | સમીકરણ એ લેસ ધેન બી લેસ ધેન સી | [214715-api-396.wav](../../out/findings/F20/clips/214715-api-396.wav) |
| N-62 | kn-IN | ಸಮೀಕರಣ: −5 × −3 = 15. | none | ಸಮೀಕರಣ ಐದು ಟೈಮ್ಸ್ ಮೂರು ಈಕ್ವಲ್ಸ್ ಹದಿನೈದು | [214715-api-397.wav](../../out/findings/F20/clips/214715-api-397.wav) |
| N-62 | kn-IN | ಸಮೀಕರಣ: 12 ÷ 4 = 3. | none | ಸಮೀಕರಣ ಹನ್ನೆರಡು ಡಿವೈಡೆಡ್ ಬೈ ನಾಲ್ಕು ಈಕ್ವಲ್ಸ್ ಮೂರು | [214715-api-398.wav](../../out/findings/F20/clips/214715-api-398.wav) |
| N-62 | kn-IN | ಸಮೀಕರಣ: a ≠ b. | none | ಸಮೀಕರಣ ಎ ನಾಟ್ ಈಕ್ವಲ್ ಟು ಬಿ | [214715-api-399.wav](../../out/findings/F20/clips/214715-api-399.wav) |
| N-62 | kn-IN | ಸಮೀಕರಣ: π ≈ 3.14. | none | ಸಮೀಕರಣ ಪಾ ಮೂರು ಪಾಯಿಂಟ್ ಒಂದು ನಾಲ್ಕು | [214715-api-400.wav](../../out/findings/F20/clips/214715-api-400.wav) |
| N-62 | kn-IN | ಸಮೀಕರಣ: x ≤ −1. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಲೆಸ್ ದ್ಯಾನ್ ಆರ್ ಈಕ್ವಲ್ ಟು ಒಂದು | [214715-api-401.wav](../../out/findings/F20/clips/214715-api-401.wav) |
| N-62 | kn-IN | ಸಮೀಕರಣ: a < b < c. | none | ಸಮೀಕರಣ ಎ ಲೆಸ್ ದ್ಯಾನ್ ಬಿ ಲೆಸ್ ದ್ಯಾನ್ ಸಿ | [214715-api-402.wav](../../out/findings/F20/clips/214715-api-402.wav) |
| N-63 | ml-IN | സമവാക്യം: −5 × −3 = 15. | none | സമവാക്യം അഞ്ച് ടൈംസ് മൂന്ന് ഈക്വൽസ് പതിനഞ്ച് | [214715-api-403.wav](../../out/findings/F20/clips/214715-api-403.wav) |
| N-63 | ml-IN | സമവാക്യം: 12 ÷ 4 = 3. | none | സമവാക്യം പന്ത്രണ്ട് ഡിവൈഡഡ് ബൈ നാല് ഈക്വൽസ് മൂന്ന് | [214715-api-404.wav](../../out/findings/F20/clips/214715-api-404.wav) |
| N-63 | ml-IN | സമവാക്യം: a ≠ b. | none | സമവാക്യം എ നോട്ട് ഈക്വൽ ടു ബി | [214715-api-405.wav](../../out/findings/F20/clips/214715-api-405.wav) |
| N-63 | ml-IN | സമവാക്യം: π ≈ 3.14. | none | സമവാക്യം പായ് മൂന്ന് പോയിന്റ് ഒന്ന് നാല് | [214715-api-406.wav](../../out/findings/F20/clips/214715-api-406.wav) |
| N-63 | ml-IN | സമവാക്യം: x ≤ −1. | none | സമവാക്യം എക്സ് ലെസ് ദാൻ ഓർ ഈക്വൽ ടു ഒന്ന് | [214715-api-407.wav](../../out/findings/F20/clips/214715-api-407.wav) |
| N-63 | ml-IN | സമവാക്യം: a < b < c. | none | സമവാക്യം എ ലെസ് ദാൻ ബി ലെസ് ദാൻ സി | [214715-api-408.wav](../../out/findings/F20/clips/214715-api-408.wav) |
| N-64 | mr-IN | समीकरण: −5 × −3 = 15. | none | समीकरण पाच टाइम्स तीन इक्वल्स पंधरा | [214715-api-409.wav](../../out/findings/F20/clips/214715-api-409.wav) |
| N-64 | mr-IN | समीकरण: 12 ÷ 4 = 3. | none | समीकरण बारा डिव्हायडेड बाय चार इक्वल्स तीन | [214715-api-410.wav](../../out/findings/F20/clips/214715-api-410.wav) |
| N-64 | mr-IN | समीकरण: a ≠ b. | none | समीकरण ए नॉट इक्वल टू बी | [214715-api-411.wav](../../out/findings/F20/clips/214715-api-411.wav) |
| N-64 | mr-IN | समीकरण: π ≈ 3.14. | none | समीकरण पाई तीन पॉईंट एक चार | [214715-api-412.wav](../../out/findings/F20/clips/214715-api-412.wav) |
| N-64 | mr-IN | समीकरण: x ≤ −1. | none | समीकरण एक्स लेस दॅन ऑर इक्वल टू एक | [214715-api-413.wav](../../out/findings/F20/clips/214715-api-413.wav) |
| N-64 | mr-IN | समीकरण: a < b < c. | none | समीकरण अ लेस दॅन बी लेस दॅन सी | [214715-api-414.wav](../../out/findings/F20/clips/214715-api-414.wav) |
| N-65 | pa-IN | ਸਮੀਕਰਨ: −5 × −3 = 15. | none | ਸਮੀਕਰਨ ਪੰਜ ਟਾਈਮਸ ਤਿੰਨ ਇਕੁਅਲਸ ਪੰਦਰਾਂ | [214715-api-415.wav](../../out/findings/F20/clips/214715-api-415.wav) |
| N-65 | pa-IN | ਸਮੀਕਰਨ: 12 ÷ 4 = 3. | none | ਸਮੀਕਰਨ ਬਾਰਾਂ ਡਿਵਾਈਡਡ ਬਾਏ ਚਾਰ ਇਕੁਅਲਸ ਤਿੰਨ। | [214715-api-416.wav](../../out/findings/F20/clips/214715-api-416.wav) |
| N-65 | pa-IN | ਸਮੀਕਰਨ: a ≠ b. | none | ਸਮੀਕਰਨ ਏ ਨੋਟ ਇਕੁਅਲ ਟੂ ਬੀ | [214715-api-417.wav](../../out/findings/F20/clips/214715-api-417.wav) |
| N-65 | pa-IN | ਸਮੀਕਰਨ: π ≈ 3.14. | none | ਸਮੀਕਰਨ ਪਾਈ ਤਿੰਨ ਪੁਆਇੰਟ ਇੱਕ ਚਾਰ | [214715-api-418.wav](../../out/findings/F20/clips/214715-api-418.wav) |
| N-65 | pa-IN | ਸਮੀਕਰਨ: x ≤ −1. | none | ਸਮੀਕਰਨ ਐਕਸ ਲੈੱਸ ਦੈਨ ਔਰ ਇਕੁਅਲ ਟੂ ਇਕ | [214715-api-419.wav](../../out/findings/F20/clips/214715-api-419.wav) |
| N-65 | pa-IN | ਸਮੀਕਰਨ: a < b < c. | none | ਸਮੀਕਰਨ ਅ ਲੈੱਸ ਦੈਨ ਬੀ ਲੈੱਸ ਦੈਨ ਸੀ | [214715-api-420.wav](../../out/findings/F20/clips/214715-api-420.wav) |
| N-66 | od-IN | ସମୀକରଣ: −5 × −3 = 15. | none | ସମୀକରଣ ପାଞ୍ଚ ଟାଇମ୍ସ ତିନି ଇକ୍ୱାଲ୍ସ ପନ୍ଦର | [214715-api-427.wav](../../out/findings/F20/clips/214715-api-427.wav) |
| N-66 | od-IN | ସମୀକରଣ: 12 ÷ 4 = 3. | none | ସମୀକରଣ ବାର ଡିଭାଇଡେଡ଼୍ ବାଏ ଚାରି ଇକ୍ୱାଲ୍ସ ତିନି | [214715-api-428.wav](../../out/findings/F20/clips/214715-api-428.wav) |
| N-66 | od-IN | ସମୀକରଣ: a ≠ b. | none | ସମେକରଣ ଏ ନଟ୍ ଇକ୍ୱାଲ୍ ଟୁ ବି | [214715-api-429.wav](../../out/findings/F20/clips/214715-api-429.wav) |
| N-66 | od-IN | ସମୀକରଣ: π ≈ 3.14. | none | ସମିକରଣ ପାଇ ତିନି ପଏଣ୍ଟ ଏକ ଚାରି | [214715-api-430.wav](../../out/findings/F20/clips/214715-api-430.wav) |
| N-66 | od-IN | ସମୀକରଣ: x ≤ −1. | none | ସମେକରଣ ଏକ୍ସ ଲେସ୍ ଦେନ୍ ଓର୍ ଇକ୍ୱାଲ୍ ଟୁ ଏକ | [214715-api-431.wav](../../out/findings/F20/clips/214715-api-431.wav) |
| N-66 | od-IN | ସମୀକରଣ: a < b < c. | none | ସମେକରଣ ଏ ଲେସ୍ ଦ୍ୟାନ୍ ବି ଲେସ୍ ଦ୍ୟାନ୍ ସି | [214715-api-432.wav](../../out/findings/F20/clips/214715-api-432.wav) |
| N-1 | en-IN | Equation: x = −7. | none | Equation X equals seven | [220458-api-1.wav](../../out/findings/F20/clips/220458-api-1.wav) |
| N-1 | en-IN | Equation: x = -7. | none | Equation x equals minus seven | [220458-api-2.wav](../../out/findings/F20/clips/220458-api-2.wav) |
| N-1 | en-IN | Emergency: 12–15 men. | none | Emergency twelve fifteen men | [220458-api-3.wav](../../out/findings/F20/clips/220458-api-3.wav) |
| N-1 | en-IN | Emergency: 10-12 people. | none | Emergency one zero one two | [220458-api-4.wav](../../out/findings/F20/clips/220458-api-4.wav) |
| N-1 | en-IN | Equation: H2SO4. | none | Equation H two S O four | [220458-api-5.wav](../../out/findings/F20/clips/220458-api-5.wav) |
| N-1 | en-IN | Equation: x^2 + y^2. | none | Equation x to the power two plus y to the power two. | [220458-api-6.wav](../../out/findings/F20/clips/220458-api-6.wav) |
| N-3 | hi-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात। | [220458-api-9.wav](../../out/findings/F20/clips/220458-api-9.wav) |
| N-3 | hi-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स माइनस सात। | [220458-api-10.wav](../../out/findings/F20/clips/220458-api-10.wav) |
| N-3 | hi-IN | आपातकाल: 12–15 men. | none | आपातकाल बारह पंद्रह मेन। | [220458-api-11.wav](../../out/findings/F20/clips/220458-api-11.wav) |
| N-3 | hi-IN | आपातकाल: 10-12 people. | none | आपातकाल एक शून्य एक दो पीपल | [220458-api-12.wav](../../out/findings/F20/clips/220458-api-12.wav) |
| N-3 | hi-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-13.wav](../../out/findings/F20/clips/220458-api-13.wav) |
| N-3 | hi-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पावर दो प्लस वाई टू द पावर दो। | [220458-api-14.wav](../../out/findings/F20/clips/220458-api-14.wav) |
| N-5 | bn-IN | সমীকরণ: x = −7. | none | সমীকরণ এক্স ইকুয়ালস সাত | [220458-api-19.wav](../../out/findings/F20/clips/220458-api-19.wav) |
| N-5 | bn-IN | সমীকরণ: x = -7. | none | সমীকরণ এক্স ইকুয়ালস মাইনাস সাত | [220458-api-20.wav](../../out/findings/F20/clips/220458-api-20.wav) |
| N-5 | bn-IN | জরুরি: 12–15 men. | none | জরুরি বারো পনেরো মেন | [220458-api-21.wav](../../out/findings/F20/clips/220458-api-21.wav) |
| N-5 | bn-IN | জরুরি: 10-12 people. | none | জরুরি এক শূন্য এক দুই পিপল | [220458-api-22.wav](../../out/findings/F20/clips/220458-api-22.wav) |
| N-5 | bn-IN | সমীকরণ: H2SO4. | none | সমীকরণ এইচ টু এস ও ফোর | [220458-api-23.wav](../../out/findings/F20/clips/220458-api-23.wav) |
| N-5 | bn-IN | সমীকরণ: x^2 + y^2. | none | সমীকরণ এক্স টু দ্য পাওয়ার দুই প্লাস ওয়াই টু দ্য পাওয়ার দুই। | [220458-api-24.wav](../../out/findings/F20/clips/220458-api-24.wav) |
| N-7 | ta-IN | சமன்பாடு: x = −7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஏழு | [220458-api-27.wav](../../out/findings/F20/clips/220458-api-27.wav) |
| N-7 | ta-IN | சமன்பாடு: x = -7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் மைனஸ் ஏழு | [220458-api-28.wav](../../out/findings/F20/clips/220458-api-28.wav) |
| N-7 | ta-IN | அவசரம்: 12–15 men. | none | அவசரம் பன்னிரண்டு பதினைந்து மென் | [220458-api-29.wav](../../out/findings/F20/clips/220458-api-29.wav) |
| N-7 | ta-IN | அவசரம்: 10-12 people. | none | அவசரம் ஒன்று பூஜ்ஜியம் ஒன்று இரண்டு பீப்புள் | [220458-api-30.wav](../../out/findings/F20/clips/220458-api-30.wav) |
| N-7 | ta-IN | சமன்பாடு: H2SO4. | none | சமன்பாடு எச் டூ எஸ் ஓ ஃபோர் | [220458-api-31.wav](../../out/findings/F20/clips/220458-api-31.wav) |
| N-7 | ta-IN | சமன்பாடு: x^2 + y^2. | none | சமன்பாடு எக்ஸ் டு த பவர் இரண்டு ப்ளஸ் ஒய் டு த பவர் இரண்டு | [220458-api-32.wav](../../out/findings/F20/clips/220458-api-32.wav) |
| N-9 | te-IN | సమీకరణం: x = −7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఏడు | [220458-api-35.wav](../../out/findings/F20/clips/220458-api-35.wav) |
| N-9 | te-IN | సమీకరణం: x = -7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ మైనస్ ఏడు | [220458-api-36.wav](../../out/findings/F20/clips/220458-api-36.wav) |
| N-9 | te-IN | అత్యవసరం: 12–15 men. | none | అత్యవసరం పన్నెండు పదిహేను మెన్ | [220458-api-37.wav](../../out/findings/F20/clips/220458-api-37.wav) |
| N-9 | te-IN | అత్యవసరం: 10-12 people. | none | అత్యవసరం ఒకటి సున్నా ఒకటి రెండు పీపుల్ | [220458-api-38.wav](../../out/findings/F20/clips/220458-api-38.wav) |
| N-9 | te-IN | సమీకరణం: H2SO4. | none | సమీకరణం హెచ్ టూ ఎస్ ఓ ఫోర్ | [220458-api-39.wav](../../out/findings/F20/clips/220458-api-39.wav) |
| N-9 | te-IN | సమీకరణం: x^2 + y^2. | none | సమీకరణం ఎక్స్ టు ద పవర్ రెండు ప్లస్ వై టు ద పవర్ రెండు | [220458-api-40.wav](../../out/findings/F20/clips/220458-api-40.wav) |
| N-11 | gu-IN | સમીકરણ: x = −7. | none | સમીકરણ એક્સ ઇક્વલ્સ સાત | [220458-api-43.wav](../../out/findings/F20/clips/220458-api-43.wav) |
| N-11 | gu-IN | સમીકરણ: x = -7. | none | સમીકરણ એક્સ ઇક્વલ્સ માઇનસ સાત | [220458-api-44.wav](../../out/findings/F20/clips/220458-api-44.wav) |
| N-11 | gu-IN | કટોકટી: 12–15 men. | none | કટોકટી બાર પંદર મેન | [220458-api-45.wav](../../out/findings/F20/clips/220458-api-45.wav) |
| N-11 | gu-IN | કટોકટી: 10-12 people. | none | કટોકટી એક શૂન્ય એક બે પીપલ | [220458-api-46.wav](../../out/findings/F20/clips/220458-api-46.wav) |
| N-11 | gu-IN | સમીકરણ: H2SO4. | none | સમીકરણ એચ ટુ એસ ઓ ફોર | [220458-api-47.wav](../../out/findings/F20/clips/220458-api-47.wav) |
| N-11 | gu-IN | સમીકરણ: x^2 + y^2. | none | સમીકરણ એક્સ ટુ ધ પાવર બે પ્લસ વાય ટુ ધ પાવર બે | [220458-api-48.wav](../../out/findings/F20/clips/220458-api-48.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = −7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಏಳು | [220458-api-51.wav](../../out/findings/F20/clips/220458-api-51.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = -7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಮೈನಸ್ ಏಳು | [220458-api-52.wav](../../out/findings/F20/clips/220458-api-52.wav) |
| N-13 | kn-IN | ತುರ್ತು: 12–15 men. | none | ತುರ್ತು ಹನ್ನೆರಡು ಹದಿನೈದು ಮೆನ್ | [220458-api-53.wav](../../out/findings/F20/clips/220458-api-53.wav) |
| N-13 | kn-IN | ತುರ್ತು: 10-12 people. | none | ತುರ್ತು ಒಂದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಪೀಪಲ್ | [220458-api-54.wav](../../out/findings/F20/clips/220458-api-54.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: H2SO4. | none | ಸಮೀಕರಣ ಎಚ್ ಟು ಎಸ್ ಓ ಫೋರ್ | [220458-api-55.wav](../../out/findings/F20/clips/220458-api-55.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x^2 + y^2. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಟು ದಿ ಪವರ್ ಎರಡು ಪ್ಲಸ್ ವೈ ಟು ದಿ ಪವರ್ ಎರಡು | [220458-api-56.wav](../../out/findings/F20/clips/220458-api-56.wav) |
| N-15 | ml-IN | സമവാക്യം: x = −7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് ഏഴ് | [220458-api-59.wav](../../out/findings/F20/clips/220458-api-59.wav) |
| N-15 | ml-IN | സമവാക്യം: x = -7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് മൈനസ് ഏഴ് | [220458-api-60.wav](../../out/findings/F20/clips/220458-api-60.wav) |
| N-15 | ml-IN | അടിയന്തരം: 12–15 men. | none | അടിയന്തരം പന്ത്രണ്ട് പതിനഞ്ച് മെൻ | [220458-api-61.wav](../../out/findings/F20/clips/220458-api-61.wav) |
| N-15 | ml-IN | അടിയന്തരം: 10-12 people. | none | അടിയന്തരം ഒന്ന് പൂജ്യം ഒന്ന് രണ്ട് പീപ്പിൾ | [220458-api-62.wav](../../out/findings/F20/clips/220458-api-62.wav) |
| N-15 | ml-IN | സമവാക്യം: H2SO4. | none | സമവാക്യം എച്ച് ടു എസ് ഓ ഫോർ | [220458-api-63.wav](../../out/findings/F20/clips/220458-api-63.wav) |
| N-15 | ml-IN | സമവാക്യം: x^2 + y^2. | none | സമവാക്യം എക്സ് ടു ദ പവർ രണ്ട് പ്ലസ് വൈ ടു ദ പവർ രണ്ട് | [220458-api-64.wav](../../out/findings/F20/clips/220458-api-64.wav) |
| N-17 | mr-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात | [220458-api-67.wav](../../out/findings/F20/clips/220458-api-67.wav) |
| N-17 | mr-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स मायनस सात | [220458-api-68.wav](../../out/findings/F20/clips/220458-api-68.wav) |
| N-17 | mr-IN | आणीबाणी: 12–15 men. | none | आणीबाणी बारा पंधरा मेन | [220458-api-69.wav](../../out/findings/F20/clips/220458-api-69.wav) |
| N-17 | mr-IN | आणीबाणी: 10-12 people. | none | आणीबाणी एक शून्य एक दोन पीपल | [220458-api-70.wav](../../out/findings/F20/clips/220458-api-70.wav) |
| N-17 | mr-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-71.wav](../../out/findings/F20/clips/220458-api-71.wav) |
| N-17 | mr-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पॉवर दोन प्लस वाय टू द पॉवर दोन | [220458-api-72.wav](../../out/findings/F20/clips/220458-api-72.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = −7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਸੱਤ। | [220458-api-75.wav](../../out/findings/F20/clips/220458-api-75.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = -7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਜ਼ ਮਾਈਨਸ ਸੱਤ। | [220458-api-76.wav](../../out/findings/F20/clips/220458-api-76.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 12–15 men. | none | ਐਮਰਜੈਂਸੀ ਬਾਰਾਂ ਪੰਦਰਾਂ ਮਈ। | [220458-api-77.wav](../../out/findings/F20/clips/220458-api-77.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 10-12 people. | none | ਐਮਰਜੈਂਸੀ ਇੱਕ ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਪੀਪਲ। | [220458-api-78.wav](../../out/findings/F20/clips/220458-api-78.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: H2SO4. | none | ਸਮੀਕਰਨ ਐਚ ਟੂ ਐਸ ਓ ਫੋਰ | [220458-api-79.wav](../../out/findings/F20/clips/220458-api-79.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x^2 + y^2. | none | ਸਮੀਕਰਨ ਐਕਸ ਟੂ ਦਾ ਪਾਵਰ ਦੋ ਪਲੱਸ ਵਾਈ ਟੂ ਦਾ ਪਾਵਰ ਦੋ। | [220458-api-80.wav](../../out/findings/F20/clips/220458-api-80.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = −7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ସାତ। | [220458-api-85.wav](../../out/findings/F20/clips/220458-api-85.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = -7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ମାଇନସ୍ ସାତ। | [220458-api-86.wav](../../out/findings/F20/clips/220458-api-86.wav) |
| N-21 | od-IN | ଜରୁରୀ: 12–15 men. | none | ଜରୁରୀ ବାର ପନ୍ଦର ମେନ୍ | [220458-api-87.wav](../../out/findings/F20/clips/220458-api-87.wav) |
| N-21 | od-IN | ଜରୁରୀ: 10-12 people. | none | ଜରୁରୀ ଏକ ଶୂନ ଏକ ଦୁଇ ପିପଲ୍ | [220458-api-88.wav](../../out/findings/F20/clips/220458-api-88.wav) |
| N-21 | od-IN | ସମୀକରଣ: H2SO4. | none | ସମୀକରଣ ଏଚ୍ ଟୁ ଏସ୍ ଓ ଫୋର୍ | [220458-api-89.wav](../../out/findings/F20/clips/220458-api-89.wav) |
| N-21 | od-IN | ସମୀକରଣ: x^2 + y^2. | none | ସମୀକରଣ ଏକ୍ସ ଟୁ ଦ ପାୱାର୍ ଦୁଇ ପ୍ଲସ୍ ୱାଇ ଟୁ ଦ ପାୱାର୍ ଦୁଇ | [220458-api-90.wav](../../out/findings/F20/clips/220458-api-90.wav) |

## F21. Powers and factorial are silent

**Severity: Critical.** '10⁻³' is said as 'ten', 'x² + y² = z²' as 'x plus y equals z', 'E = mc²' as 'E equals MC', '5! = 120' as 'five equals 120', '∛27' as '27'. 'x^2' is read correctly. All 11 languages, two voices (Tamil: one voice). Extends F19.

Source runs: `skill-1798474032429-1` (2026-12-28-213712-api-live), `skill-1798474635664-1` (2026-12-28-214715-api-live), `skill-1798475698301-1` (2026-12-28-220458-api-live). Every request and reply: [F21/evidence.json](F21/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-23 | en-IN | Equation: x² + y² = z². | none | Equation x plus y equals z | [213712-api-145.wav](../../out/findings/F21/clips/213712-api-145.wav) |
| N-23 | en-IN | Equation: √16 = 4. | none | Equation square root sixteen equals four | [213712-api-146.wav](../../out/findings/F21/clips/213712-api-146.wav) |
| N-23 | en-IN | Equation: ∛27 = 3. | none | Equation twenty seven equals three | [213712-api-147.wav](../../out/findings/F21/clips/213712-api-147.wav) |
| N-23 | en-IN | Equation: 10⁻³. | none | Equation ten | [213712-api-148.wav](../../out/findings/F21/clips/213712-api-148.wav) |
| N-23 | en-IN | Equation: 2^10 = 1024. | none | Equation two to the power ten equals one zero two four | [213712-api-149.wav](../../out/findings/F21/clips/213712-api-149.wav) |
| N-23 | en-IN | Equation: 5! = 120. | none | Equation five equals one hundred and twenty | [213712-api-150.wav](../../out/findings/F21/clips/213712-api-150.wav) |
| N-24 | hi-IN | समीकरण: x² + y² = z². | none | समीकरण एक्स प्लस वाई इक्वल्स ज़ेड। | [213712-api-157.wav](../../out/findings/F21/clips/213712-api-157.wav) |
| N-24 | hi-IN | समीकरण: √16 = 4. | none | समीकरण स्क्वेयर रूट सोलह इक्वल्स चार। | [213712-api-158.wav](../../out/findings/F21/clips/213712-api-158.wav) |
| N-24 | hi-IN | समीकरण: ∛27 = 3. | none | समीकरण सत्ताईस इक्वल्स तीन। | [213712-api-159.wav](../../out/findings/F21/clips/213712-api-159.wav) |
| N-24 | hi-IN | समीकरण: 10⁻³. | none | समीकरण दस। | [213712-api-160.wav](../../out/findings/F21/clips/213712-api-160.wav) |
| N-24 | hi-IN | समीकरण: 2^10 = 1024. | none | समीकरण दो टू द पावर दस इक्वल्स एक शून्य दो चार। | [213712-api-161.wav](../../out/findings/F21/clips/213712-api-161.wav) |
| N-24 | hi-IN | समीकरण: 5! = 120. | none | समीकरण पाँच इक्वल्स एक सौ बीस। | [213712-api-162.wav](../../out/findings/F21/clips/213712-api-162.wav) |
| N-25 | bn-IN | সমীকরণ: x² + y² = z². | none | সমীকরণ এক্স প্লাস ওয়াই ইকুয়ালস জেড | [213712-api-163.wav](../../out/findings/F21/clips/213712-api-163.wav) |
| N-25 | bn-IN | সমীকরণ: √16 = 4. | none | সমীকরণ স্কোয়ার রুট ষোল ইকুয়েলস চার | [213712-api-164.wav](../../out/findings/F21/clips/213712-api-164.wav) |
| N-25 | bn-IN | সমীকরণ: ∛27 = 3. | none | সমীকরণ সাতাশ ইকুয়ালস তিন | [213712-api-165.wav](../../out/findings/F21/clips/213712-api-165.wav) |
| N-25 | bn-IN | সমীকরণ: 10⁻³. | none | সমীকরণ দশ। | [213712-api-166.wav](../../out/findings/F21/clips/213712-api-166.wav) |
| N-25 | bn-IN | সমীকরণ: 2^10 = 1024. | none | সমীকরণ দুই টু দ্য পাওয়ার দশ ইকুয়ালস এক শূন্য দুই চার | [213712-api-167.wav](../../out/findings/F21/clips/213712-api-167.wav) |
| N-25 | bn-IN | সমীকরণ: 5! = 120. | none | সমীকরণ পাঁচ ইকুয়ালস একশো বিশ | [213712-api-168.wav](../../out/findings/F21/clips/213712-api-168.wav) |
| N-26 | ta-IN | சமன்பாடு: x² + y² = z². | none | சமன்பாடு எக்ஸ் ப்ளஸ் ஒய் ஈக்குவல்ஸ் ஜெட் | [213712-api-169.wav](../../out/findings/F21/clips/213712-api-169.wav) |
| N-26 | ta-IN | சமன்பாடு: √16 = 4. | none | சமன்பாடு ஸ்கொயர் ரூட் பதினாறு ஈக்குவல்ஸ் நான்கு | [213712-api-170.wav](../../out/findings/F21/clips/213712-api-170.wav) |
| N-26 | ta-IN | சமன்பாடு: ∛27 = 3. | none | சமன்பாடு இருபத்தி ஏழு ஈக்குவல்ஸ் மூன்று | [213712-api-171.wav](../../out/findings/F21/clips/213712-api-171.wav) |
| N-26 | ta-IN | சமன்பாடு: 10⁻³. | none | சமன்பாடு பத்து | [213712-api-172.wav](../../out/findings/F21/clips/213712-api-172.wav) |
| N-26 | ta-IN | சமன்பாடு: 2^10 = 1024. | none | சமன்பாடு இரண்டு டு பவர் பத்து ஈக்குவல்ஸ் ஒன்று பூஜ்ஜியம் இரண்டு நான்கு | [213712-api-173.wav](../../out/findings/F21/clips/213712-api-173.wav) |
| N-26 | ta-IN | சமன்பாடு: 5! = 120. | none | சமன்பாடு ஐந்து ஈக்குவல்ஸ் நூற்றி இருபது | [213712-api-174.wav](../../out/findings/F21/clips/213712-api-174.wav) |
| N-27 | te-IN | సమీకరణం: x² + y² = z². | none | సమీకరణం ఎక్స్ ప్లస్ వై ఈక్వల్స్ జెడ్ | [213712-api-175.wav](../../out/findings/F21/clips/213712-api-175.wav) |
| N-27 | te-IN | సమీకరణం: √16 = 4. | none | సమీకరణం స్క్వేర్ రూట్ పదహారు ఈక్వల్స్ నాలుగు | [213712-api-176.wav](../../out/findings/F21/clips/213712-api-176.wav) |
| N-27 | te-IN | సమీకరణం: ∛27 = 3. | none | సమీకరణం ఇరవై ఏడు ఈక్వల్స్ మూడు | [213712-api-177.wav](../../out/findings/F21/clips/213712-api-177.wav) |
| N-27 | te-IN | సమీకరణం: 10⁻³. | none | సమీకరణం పది | [213712-api-178.wav](../../out/findings/F21/clips/213712-api-178.wav) |
| N-27 | te-IN | సమీకరణం: 2^10 = 1024. | none | సమీకరణం రెండు టు ద పవర్ పది ఈక్వల్స్ ఒకటి సున్నా రెండు నాలుగు | [213712-api-179.wav](../../out/findings/F21/clips/213712-api-179.wav) |
| N-27 | te-IN | సమీకరణం: 5! = 120. | none | సమీకరణం ఐదు ఈక్వల్స్ నూట ఇరవై | [213712-api-180.wav](../../out/findings/F21/clips/213712-api-180.wav) |
| N-28 | gu-IN | સમીકરણ: x² + y² = z². | none | સમીકરણ એક્સ પ્લસ વાય ઇક્વલ્સ ઝેડ | [213712-api-181.wav](../../out/findings/F21/clips/213712-api-181.wav) |
| N-28 | gu-IN | સમીકરણ: √16 = 4. | none | સમીકરણ સ્ક્વેર રૂટ સોળ ઇક્વલ્સ ચાર | [213712-api-182.wav](../../out/findings/F21/clips/213712-api-182.wav) |
| N-28 | gu-IN | સમીકરણ: ∛27 = 3. | none | સમીકરણ સત્યાવીસ ઇક્વલ્સ ત્રણ | [213712-api-183.wav](../../out/findings/F21/clips/213712-api-183.wav) |
| N-28 | gu-IN | સમીકરણ: 10⁻³. | none | સમીકરણ દસ | [213712-api-184.wav](../../out/findings/F21/clips/213712-api-184.wav) |
| N-28 | gu-IN | સમીકરણ: 2^10 = 1024. | none | સમીકરણ બે ટુ ધ પાવર દસ ઇક્વલ્સ એક શૂન્ય બે ચાર | [213712-api-185.wav](../../out/findings/F21/clips/213712-api-185.wav) |
| N-28 | gu-IN | સમીકરણ: 5! = 120. | none | સમીકરણ પાંચ ઇક્વલ્સ એકસો વીસ | [213712-api-186.wav](../../out/findings/F21/clips/213712-api-186.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: x² + y² = z². | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಪ್ಲಸ್ ವೈ ಈಕ್ವಲ್ಸ್ ಝೆಡ್ | [213712-api-193.wav](../../out/findings/F21/clips/213712-api-193.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: √16 = 4. | none | ಸಮೀಕರಣ ಸ್ಕ್ವೇರ್ ರೂಟ್ ಹದಿನಾರು ಈಕ್ವಲ್ಸ್ ನಾಲ್ಕು | [213712-api-194.wav](../../out/findings/F21/clips/213712-api-194.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: ∛27 = 3. | none | ಸಮೀಕರಣ ಇಪ್ಪತ್ತೇಳು ಈಕ್ವಲ್ಸ್ ಮೂರು | [213712-api-195.wav](../../out/findings/F21/clips/213712-api-195.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 10⁻³. | none | ಸಮೀಕರಣ ಹತ್ತು | [213712-api-196.wav](../../out/findings/F21/clips/213712-api-196.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 2^10 = 1024. | none | ಸಮೀಕರಣ ಎರಡು ತುದ ಪವರ್ ಹತ್ತು ಈಕ್ವಲ್ಸ್ ಒಂದು ಸೊನ್ನೆ ಎರಡು ನಾಲ್ಕು | [213712-api-197.wav](../../out/findings/F21/clips/213712-api-197.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 5! = 120. | none | ಸಮೀಕರಣ ಐದು ಈಕ್ವಲ್ಸ್ ನು | [213712-api-198.wav](../../out/findings/F21/clips/213712-api-198.wav) |
| N-30 | ml-IN | സമവാക്യം: x² + y² = z². | none | സമവാക്യം എക്സ് പ്ലസ് വൈ ഈക്വൽസ് സെഡ് | [213712-api-199.wav](../../out/findings/F21/clips/213712-api-199.wav) |
| N-30 | ml-IN | സമവാക്യം: √16 = 4. | none | സമവാക്യം സ്ക്വയർ റൂട്ട് പതിനാറ് ഈക്വൽസ് നാല് | [213712-api-200.wav](../../out/findings/F21/clips/213712-api-200.wav) |
| N-30 | ml-IN | സമവാക്യം: ∛27 = 3. | none | സമവാക്യം ഇരുപത്തിയേഴ് ഈക്വൽസ് മൂന്ന് | [213712-api-201.wav](../../out/findings/F21/clips/213712-api-201.wav) |
| N-30 | ml-IN | സമവാക്യം: 10⁻³. | none | സമവാക്യം പത്ത് | [213712-api-202.wav](../../out/findings/F21/clips/213712-api-202.wav) |
| N-30 | ml-IN | സമവാക്യം: 2^10 = 1024. | none | സമവാക്യം രണ്ട് ടു ദി പവർ പത്ത് ഈക്വൽസ് ഒന്ന് പൂജ്യം രണ്ട് നാല് | [213712-api-203.wav](../../out/findings/F21/clips/213712-api-203.wav) |
| N-30 | ml-IN | സമവാക്യം: 5! = 120. | none | സമവാക്യം അഞ്ച് ഈക്വൽസ് ഒരു നൂറ്റി ഇരുപത് | [213712-api-204.wav](../../out/findings/F21/clips/213712-api-204.wav) |
| N-31 | mr-IN | समीकरण: x² + y² = z². | none | समीकरण एक्स प्लस वाय इक्वल्स झी | [213712-api-211.wav](../../out/findings/F21/clips/213712-api-211.wav) |
| N-31 | mr-IN | समीकरण: √16 = 4. | none | समीकरण स्क्वेअर रूट सोळा इक्वल्स चार | [213712-api-212.wav](../../out/findings/F21/clips/213712-api-212.wav) |
| N-31 | mr-IN | समीकरण: ∛27 = 3. | none | समीकरण सत्तावीस इक्वल्स तीन | [213712-api-213.wav](../../out/findings/F21/clips/213712-api-213.wav) |
| N-31 | mr-IN | समीकरण: 10⁻³. | none | समीकरण दहा | [213712-api-214.wav](../../out/findings/F21/clips/213712-api-214.wav) |
| N-31 | mr-IN | समीकरण: 2^10 = 1024. | none | समीकरण दोन टू द पावर दहा इक्वल्स एक शून्य दोन चार | [213712-api-215.wav](../../out/findings/F21/clips/213712-api-215.wav) |
| N-31 | mr-IN | समीकरण: 5! = 120. | none | समीकरण पाच इक्वल्स एकशे वीस | [213712-api-216.wav](../../out/findings/F21/clips/213712-api-216.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: x² + y² = z². | none | ਸਮੀਕਰਨ ਐਕਸ ਪਲੱਸ ਵਾਈ ਇਕੁਅਲਜ਼ ਜ਼ੀ | [213712-api-217.wav](../../out/findings/F21/clips/213712-api-217.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: √16 = 4. | none | ਸਮੀਕਰਨ ਸਕੁਏਅਰ ਰੂਟ ਸੋਲਾਂ ਇਕੁਅਲਸ ਚਾਰ। | [213712-api-218.wav](../../out/findings/F21/clips/213712-api-218.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: ∛27 = 3. | none | ਸਮੀਕਰਨ ਸਤਾਈ ਇਕੁਅਲਜ਼ ਤਿੰਨ। | [213712-api-219.wav](../../out/findings/F21/clips/213712-api-219.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 10⁻³. | none | ਸਮੀਕਰਨ ਦੱਸ | [213712-api-220.wav](../../out/findings/F21/clips/213712-api-220.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 2^10 = 1024. | none | ਸਮੀਕਰਨ ਦੋ ਟੂ ਦੀ ਪਾਵਰ ਦਸ ਇਕੁਅਲਸ ਇੱਕ ਸਿਫ਼ਰ ਦੋ ਚਾਰ। | [213712-api-221.wav](../../out/findings/F21/clips/213712-api-221.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 5! = 120. | none | ਸਮੀਕਰਨ ਪੰਜ ਇਕੁਅਲਸ ਇੱਕ ਸੌ ਵੀਹ। | [213712-api-222.wav](../../out/findings/F21/clips/213712-api-222.wav) |
| N-33 | od-IN | ସମୀକରଣ: x² + y² = z². | none | ସମୀକରଣ ଏକ୍ସ ପ୍ଲସ୍ ୱାଇ ଇକ୍ୱାଲ୍ସ ଜେଡ୍ | [213712-api-223.wav](../../out/findings/F21/clips/213712-api-223.wav) |
| N-33 | od-IN | ସମୀକରଣ: √16 = 4. | none | ସମୀକରଣ ସ୍କୋୟାର୍ ରୁଟ୍ ଷୋହଳ ଇକ୍ୱାଲ୍ସ ଚାରି। | [213712-api-224.wav](../../out/findings/F21/clips/213712-api-224.wav) |
| N-33 | od-IN | ସମୀକରଣ: ∛27 = 3. | none | ସମୀକରଣ ସତାଇଶ ଇକ୍ୱେଲ୍ସ ତିନି | [213712-api-225.wav](../../out/findings/F21/clips/213712-api-225.wav) |
| N-33 | od-IN | ସମୀକରଣ: 10⁻³. | none | ସମୀକରଣ ଦଶ | [213712-api-226.wav](../../out/findings/F21/clips/213712-api-226.wav) |
| N-33 | od-IN | ସମୀକରଣ: 2^10 = 1024. | none | ସମୀକରଣ ଦି ଟୁ ଦ ପାୱାର୍ ଦଶ ଇକ୍ୱାଲ୍ସ ଏକ ଶୂନ୍ୟ ଦୁଇ ଚାରି। | [213712-api-227.wav](../../out/findings/F21/clips/213712-api-227.wav) |
| N-33 | od-IN | ସମୀକରଣ: 5! = 120. | none | ସମୀକରଣ ପାଞ୍ଚ ଇକ୍ୱାଲ୍ସ ଶହେ କୋଡ଼ିଏ | [213712-api-228.wav](../../out/findings/F21/clips/213712-api-228.wav) |
| N-23 | en-IN | Equation: E = mc². | none | Equation E equals M C | [214715-api-133.wav](../../out/findings/F21/clips/214715-api-133.wav) |
| N-23 | en-IN | Equation: H₂SO₄. | none | Equation H S O | [214715-api-134.wav](../../out/findings/F21/clips/214715-api-134.wav) |
| N-23 | en-IN | Equation: 9.8 m/s². | none | Equation nine point eight meter per second squared | [214715-api-135.wav](../../out/findings/F21/clips/214715-api-135.wav) |
| N-23 | en-IN | Equation: 6.02 × 10²³. | none | Equation six point zero two times ten | [214715-api-136.wav](../../out/findings/F21/clips/214715-api-136.wav) |
| N-23 | en-IN | Equation: 3/4 + 1/4 = 1. | none | Equation three by four plus one by four equals one. | [214715-api-137.wav](../../out/findings/F21/clips/214715-api-137.wav) |
| N-23 | en-IN | Equation: \|−5\| = 5. | none | Equation five equals five | [214715-api-138.wav](../../out/findings/F21/clips/214715-api-138.wav) |
| N-24 | hi-IN | समीकरण: E = mc². | none | समीकरण ई इक्वल्स एम सी। | [214715-api-145.wav](../../out/findings/F21/clips/214715-api-145.wav) |
| N-24 | hi-IN | समीकरण: H₂SO₄. | none | समीकरण एच एस ओ | [214715-api-146.wav](../../out/findings/F21/clips/214715-api-146.wav) |
| N-24 | hi-IN | समीकरण: 9.8 m/s². | none | समीकरण नौ दशमलव आठ मीटर पर सेकंड स्क्वेयर्ड। | [214715-api-147.wav](../../out/findings/F21/clips/214715-api-147.wav) |
| N-24 | hi-IN | समीकरण: 6.02 × 10²³. | none | समीकरण छः पॉइंट शून्य दो टाइम्स टेन | [214715-api-148.wav](../../out/findings/F21/clips/214715-api-148.wav) |
| N-24 | hi-IN | समीकरण: 3/4 + 1/4 = 1. | none | समीकरण तीन बाय चार प्लस एक बाय चार इक्वल्स एक। | [214715-api-149.wav](../../out/findings/F21/clips/214715-api-149.wav) |
| N-24 | hi-IN | समीकरण: \|−5\| = 5. | none | समीकरण पाँच इक्वल्स पाँच। | [214715-api-150.wav](../../out/findings/F21/clips/214715-api-150.wav) |
| N-25 | bn-IN | সমীকরণ: E = mc². | none | সমীকরণ ই ইকুয়ালস এন সি | [214715-api-151.wav](../../out/findings/F21/clips/214715-api-151.wav) |
| N-25 | bn-IN | সমীকরণ: H₂SO₄. | none | সমীকরণ এইচ এস ও | [214715-api-152.wav](../../out/findings/F21/clips/214715-api-152.wav) |
| N-25 | bn-IN | সমীকরণ: 9.8 m/s². | none | সমীকরণ নয় দশমিক আট মিটার পার সেকেন্ড স্কোয়ার। | [214715-api-153.wav](../../out/findings/F21/clips/214715-api-153.wav) |
| N-25 | bn-IN | সমীকরণ: 6.02 × 10²³. | none | সমীকরণ ছয় পয়েন্ট শূন্য দুই টাইমস টেন পয়েন্ট | [214715-api-154.wav](../../out/findings/F21/clips/214715-api-154.wav) |
| N-25 | bn-IN | সমীকরণ: 3/4 + 1/4 = 1. | none | সমীকরণ তিন বাই চার প্লাস এক বাই চার ইকুয়ালস এক | [214715-api-155.wav](../../out/findings/F21/clips/214715-api-155.wav) |
| N-25 | bn-IN | সমীকরণ: \|−5\| = 5. | none | সমীকরণ পাঁচ ইকুয়ালস পাঁচ | [214715-api-156.wav](../../out/findings/F21/clips/214715-api-156.wav) |
| N-26 | ta-IN | சமன்பாடு: E = mc². | none | சமன்பாடு ஈ ஈக்வல்ஸ் எம் சி | [214715-api-157.wav](../../out/findings/F21/clips/214715-api-157.wav) |
| N-26 | ta-IN | சமன்பாடு: H₂SO₄. | none | சமன்பாடு எச்எஸ்ஓ. | [214715-api-158.wav](../../out/findings/F21/clips/214715-api-158.wav) |
| N-26 | ta-IN | சமன்பாடு: 9.8 m/s². | none | சமன்பாடு ஒன்பது புள்ளி எட்டு மீட்டர் பர் செகண்ட் ஸ்கொயர்டு | [214715-api-159.wav](../../out/findings/F21/clips/214715-api-159.wav) |
| N-26 | ta-IN | சமன்பாடு: 6.02 × 10²³. | none | சமன்பாடு ஆறு பாயிண்ட் பூஜ்ஜியம் இரண்டு டைம்ஸ் டெக் | [214715-api-160.wav](../../out/findings/F21/clips/214715-api-160.wav) |
| N-26 | ta-IN | சமன்பாடு: 3/4 + 1/4 = 1. | none | சமன்பாடு மூன்று பை நான்கு பிளஸ் ஒன்று பை நான்கு ஈக்குவல்ஸ் ஒன்று | [214715-api-161.wav](../../out/findings/F21/clips/214715-api-161.wav) |
| N-26 | ta-IN | சமன்பாடு: \|−5\| = 5. | none | சமன்பாடு ஐந்து ஈக்குவல்ஸ் ஐந்து | [214715-api-162.wav](../../out/findings/F21/clips/214715-api-162.wav) |
| N-27 | te-IN | సమీకరణం: E = mc². | none | సమీకరణం ఈ ఈక్వల్స్ ఎం సి | [214715-api-169.wav](../../out/findings/F21/clips/214715-api-169.wav) |
| N-27 | te-IN | సమీకరణం: H₂SO₄. | none | సమీకరణం హెచ్ ఎస్ ఓ | [214715-api-170.wav](../../out/findings/F21/clips/214715-api-170.wav) |
| N-27 | te-IN | సమీకరణం: 9.8 m/s². | none | సమీకరణం తొమ్మిది దశాంశం ఎనిమిది మీటర్ పర్ సెకండ్ స్క్వేర్డ్ | [214715-api-171.wav](../../out/findings/F21/clips/214715-api-171.wav) |
| N-27 | te-IN | సమీకరణం: 6.02 × 10²³. | none | సమీకరణం ఆరు పాయింట్ సున్నా రెండు టైమ్స్ | [214715-api-172.wav](../../out/findings/F21/clips/214715-api-172.wav) |
| N-27 | te-IN | సమీకరణం: 3/4 + 1/4 = 1. | none | సమీకరణం మూడు బై నాలుగు ప్లస్ ఒకటి బై నాలుగు ఈక్వల్స్ ఒకటి | [214715-api-173.wav](../../out/findings/F21/clips/214715-api-173.wav) |
| N-27 | te-IN | సమీకరణం: \|−5\| = 5. | none | సమీకరణం ఐదు ఈక్వల్స్ ఐదు | [214715-api-174.wav](../../out/findings/F21/clips/214715-api-174.wav) |
| N-28 | gu-IN | સમીકરણ: E = mc². | none | સમીકરણ ઈ ઇક્વલ્સ એમ સી | [214715-api-175.wav](../../out/findings/F21/clips/214715-api-175.wav) |
| N-28 | gu-IN | સમીકરણ: H₂SO₄. | none | સમીકરણ એચ એસ ઓ | [214715-api-176.wav](../../out/findings/F21/clips/214715-api-176.wav) |
| N-28 | gu-IN | સમીકરણ: 9.8 m/s². | none | સમીકરણ નવ દશાંશ આઠ મીટર પર સેકન્ડ સ્ક્વેડ | [214715-api-177.wav](../../out/findings/F21/clips/214715-api-177.wav) |
| N-28 | gu-IN | સમીકરણ: 6.02 × 10²³. | none | સમીકરણ છ પોઇન્ટ શૂન્ય બે ટાઇમ્સ ડ | [214715-api-178.wav](../../out/findings/F21/clips/214715-api-178.wav) |
| N-28 | gu-IN | સમીકરણ: 3/4 + 1/4 = 1. | none | સમીકરણ ત્રણ બાય ચાર પ્લસ એક બાય ચાર ઇક્વલ્સ એક | [214715-api-179.wav](../../out/findings/F21/clips/214715-api-179.wav) |
| N-28 | gu-IN | સમીકરણ: \|−5\| = 5. | none | સમીકરણ પાંચ ઇક્વલ્સ પાંચ | [214715-api-180.wav](../../out/findings/F21/clips/214715-api-180.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: E = mc². | none | ಸಮೀಕರಣ ಇ ಈಕ್ವಲ್ಸ್ ಎಂ ಸಿ | [214715-api-181.wav](../../out/findings/F21/clips/214715-api-181.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: H₂SO₄. | none | ಸಮೀಕರಣಾ ಎಚ್ ಎಸ್ ಓ | [214715-api-182.wav](../../out/findings/F21/clips/214715-api-182.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 9.8 m/s². | none | ಸಮೀಕರಣ ಒಂಬತ್ತು ದಶಾಂಶ ಎಂಟು ಮೀಟರ್ ಪರ್ ಸೆಕೆಂಡ್ ಸ್ಕ್ವೇರ್ | [214715-api-183.wav](../../out/findings/F21/clips/214715-api-183.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 6.02 × 10²³. | none | ಸಮೀಕರಣ ಆರು ಪಾಯಿಂಟ್ ಸೊನ್ನೆ ಎರಡು ಟೈಮ್ಸ್ ಟೆನ್ | [214715-api-184.wav](../../out/findings/F21/clips/214715-api-184.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 3/4 + 1/4 = 1. | none | ಸಮೀಕರಣ ಮೂರು ಬೈ ನಾಲ್ಕು ಪ್ಲಸ್ ಒಂದು ಬೈ ನಾಲ್ಕು ಈಕ್ವಲ್ಸ್ ಒಂದು | [214715-api-185.wav](../../out/findings/F21/clips/214715-api-185.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: \|−5\| = 5. | none | ಸಮೀಕರಣ ಐದು ಈಕ್ವಲ್ಸ್ ಐದು | [214715-api-186.wav](../../out/findings/F21/clips/214715-api-186.wav) |
| N-30 | ml-IN | സമവാക്യം: E = mc². | none | സമവാക്യം ഇ ഈക്വൽസ് എം സി | [214715-api-187.wav](../../out/findings/F21/clips/214715-api-187.wav) |
| N-30 | ml-IN | സമവാക്യം: H₂SO₄. | none | സമവാക്യം എച്ച് എസ് ഓ | [214715-api-188.wav](../../out/findings/F21/clips/214715-api-188.wav) |
| N-30 | ml-IN | സമവാക്യം: 9.8 m/s². | none | സമവാക്യം ഒമ്പത് ദശാംശം എട്ട് മീറ്റർ പെർ സെക്കൻഡ് സ്ക്വയർ | [214715-api-189.wav](../../out/findings/F21/clips/214715-api-189.wav) |
| N-30 | ml-IN | സമവാക്യം: 6.02 × 10²³. | none | സമവാക്യം ആറ് പോയിന്റ് പൂജ്യം രണ്ട് ടൈംസ് | [214715-api-190.wav](../../out/findings/F21/clips/214715-api-190.wav) |
| N-30 | ml-IN | സമവാക്യം: 3/4 + 1/4 = 1. | none | സമവാക്യം മൂന്ന് ബൈ നാല് പ്ലസ് ഒന്ന് ബൈ നാല് ഈക്വൽസ് ഒന്ന് | [214715-api-191.wav](../../out/findings/F21/clips/214715-api-191.wav) |
| N-30 | ml-IN | സമവാക്യം: \|−5\| = 5. | none | സമവാക്യം അഞ്ച് ഈക്വൽസ് അഞ്ച് | [214715-api-192.wav](../../out/findings/F21/clips/214715-api-192.wav) |
| N-31 | mr-IN | समीकरण: E = mc². | none | समीकरण ई इक्वल्स एम सी | [214715-api-193.wav](../../out/findings/F21/clips/214715-api-193.wav) |
| N-31 | mr-IN | समीकरण: H₂SO₄. | none | समीकरण एच एस ओ | [214715-api-194.wav](../../out/findings/F21/clips/214715-api-194.wav) |
| N-31 | mr-IN | समीकरण: 9.8 m/s². | none | समीकरण नऊ दशांश आठ मीटर पर सेकंड स्क्वेअर्ड | [214715-api-195.wav](../../out/findings/F21/clips/214715-api-195.wav) |
| N-31 | mr-IN | समीकरण: 6.02 × 10²³. | none | समीकरण सहा पॉईंट शून्य दोन टाइम्स टेन | [214715-api-196.wav](../../out/findings/F21/clips/214715-api-196.wav) |
| N-31 | mr-IN | समीकरण: 3/4 + 1/4 = 1. | none | समीकरण तीन बाय चार प्लस एक बाय चार इक्वल्स एक | [214715-api-197.wav](../../out/findings/F21/clips/214715-api-197.wav) |
| N-31 | mr-IN | समीकरण: \|−5\| = 5. | none | समीकरण पाच इक्वल्स पाच | [214715-api-198.wav](../../out/findings/F21/clips/214715-api-198.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: E = mc². | none | ਸਮੀਕਰਨ ਈ ਇਕੁਅਲਜ਼ ਐਮ ਸੀ | [214715-api-199.wav](../../out/findings/F21/clips/214715-api-199.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: H₂SO₄. | none | ਸਮੀਕਰਨ ਐਚ ਐਸ ਓ | [214715-api-200.wav](../../out/findings/F21/clips/214715-api-200.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 9.8 m/s². | none | ਸਮੀਕਰਨ ਨੌਂ ਦਸ਼ਮਲਵ ਅੱਠ ਮੀਟਰ ਪਰ ਸੈਕਿੰਡ ਸਕੁਐਡ। | [214715-api-201.wav](../../out/findings/F21/clips/214715-api-201.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 6.02 × 10²³. | none | ਸਮੀਕਰਨ ਛੇ ਪੁਆਇੰਟ ਸਿਫ਼ਰ ਦੋ ਟਾਈਮਜ਼ ਟੈਨ | [214715-api-202.wav](../../out/findings/F21/clips/214715-api-202.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 3/4 + 1/4 = 1. | none | ਸਮੀਕਰਨ ਤਿੰਨ ਬਾਈ ਚਾਰ ਪਲੱਸ ਇੱਕ ਬਾਈ ਚਾਰ ਇਕੁਅਲਸ ਇੱਕ। | [214715-api-203.wav](../../out/findings/F21/clips/214715-api-203.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: \|−5\| = 5. | none | ਸਮੀਕਰਨ ਪੰਜ ਇਕੁਅਲਸ ਪੰਜ। | [214715-api-204.wav](../../out/findings/F21/clips/214715-api-204.wav) |
| N-33 | od-IN | ସମୀକରଣ: E = mc². | none | ସମୀକରଣ ଇ ଇକ୍ୱାଲ୍ସ ଏମ୍ ସି | [214715-api-205.wav](../../out/findings/F21/clips/214715-api-205.wav) |
| N-33 | od-IN | ସମୀକରଣ: H₂SO₄. | none | ସମିକରଣ ଏଚ୍ ଏସ୍ ଓ | [214715-api-206.wav](../../out/findings/F21/clips/214715-api-206.wav) |
| N-33 | od-IN | ସମୀକରଣ: 9.8 m/s². | none | ସମୀକରଣ ନଅ ଦଶମିକ ଆଠ ମିଟର ପର୍ ସେକେଣ୍ଡ ସ୍କୋୟାର୍ଡ | [214715-api-207.wav](../../out/findings/F21/clips/214715-api-207.wav) |
| N-33 | od-IN | ସମୀକରଣ: 6.02 × 10²³. | none | ସମୀକରଣ ଛଅ ପଏଣ୍ଟ ଶୂନ ଦୁଇ ଟାଇମ୍ସ | [214715-api-208.wav](../../out/findings/F21/clips/214715-api-208.wav) |
| N-33 | od-IN | ସମୀକରଣ: 3/4 + 1/4 = 1. | none | ସମୀକରଣ ତିନି ବାଇ ଚାରି ପ୍ଲସ୍ ଏକ ବାଇ ଚାରି ଇକ୍ୱାଲ୍ସ ଏକ | [214715-api-209.wav](../../out/findings/F21/clips/214715-api-209.wav) |
| N-33 | od-IN | ସମୀକରଣ: \|−5\| = 5. | none | ସମୀକରଣ ପାଞ୍ଚ ଇକ୍ୱାଲ୍ସ ପାଞ୍ଚ | [214715-api-210.wav](../../out/findings/F21/clips/214715-api-210.wav) |
| N-34 | en-IN | Equation: (a+b)². | none | Equation A plus B | [214715-api-217.wav](../../out/findings/F21/clips/214715-api-217.wav) |
| N-34 | en-IN | Equation: x = 5 ± 0.2. | none | Equation x equals five plus or minus zero point two | [214715-api-218.wav](../../out/findings/F21/clips/214715-api-218.wav) |
| N-34 | en-IN | Equation: ∫ x dx. | none | Equation integral x d x | [214715-api-219.wav](../../out/findings/F21/clips/214715-api-219.wav) |
| N-34 | en-IN | Equation: Σ n = 55. | none | Equation sigma n equals fifty five | [214715-api-220.wav](../../out/findings/F21/clips/214715-api-220.wav) |
| N-34 | en-IN | Equation: x → ∞. | none | Equation X gives infinity. | [214715-api-221.wav](../../out/findings/F21/clips/214715-api-221.wav) |
| N-34 | en-IN | Equation: ∴ x = −7. | none | Equation x equals seven | [214715-api-222.wav](../../out/findings/F21/clips/214715-api-222.wav) |
| N-35 | hi-IN | समीकरण: (a+b)². | none | समीकरण ए प्लस पी | [214715-api-229.wav](../../out/findings/F21/clips/214715-api-229.wav) |
| N-35 | hi-IN | समीकरण: x = 5 ± 0.2. | none | समीकरण एक्स इक्वल्स पाँच प्लस और माइनस शून्य पॉइंट दो। | [214715-api-230.wav](../../out/findings/F21/clips/214715-api-230.wav) |
| N-35 | hi-IN | समीकरण: ∫ x dx. | none | समीकरण इंटीग्रल एक्स डी एक्स | [214715-api-231.wav](../../out/findings/F21/clips/214715-api-231.wav) |
| N-35 | hi-IN | समीकरण: Σ n = 55. | none | समीकरण सिग्मा एन इक्वल्स पचपन। | [214715-api-232.wav](../../out/findings/F21/clips/214715-api-232.wav) |
| N-35 | hi-IN | समीकरण: x → ∞. | none | समीकरण एक्स गिव्स इन्फिनिटी। | [214715-api-233.wav](../../out/findings/F21/clips/214715-api-233.wav) |
| N-35 | hi-IN | समीकरण: ∴ x = −7. | none | समीकरण एक्स इक्वल सात। | [214715-api-234.wav](../../out/findings/F21/clips/214715-api-234.wav) |
| N-36 | bn-IN | সমীকরণ: (a+b)². | none | সমীকরণ এ প্লাস বি | [214715-api-235.wav](../../out/findings/F21/clips/214715-api-235.wav) |
| N-36 | bn-IN | সমীকরণ: x = 5 ± 0.2. | none | সমীকরণ এক্স ইকুয়ালস পাঁচ প্লাস অর মাইনাস শূন্য পয়েন্ট দুই | [214715-api-236.wav](../../out/findings/F21/clips/214715-api-236.wav) |
| N-36 | bn-IN | সমীকরণ: ∫ x dx. | none | সমীকরণ ইন্টিগ্রেল এক্স ডি এক্স | [214715-api-237.wav](../../out/findings/F21/clips/214715-api-237.wav) |
| N-36 | bn-IN | সমীকরণ: Σ n = 55. | none | সমীকরণ সিগমা এন ইকুয়ালস পঞ্চান্ন | [214715-api-238.wav](../../out/findings/F21/clips/214715-api-238.wav) |
| N-36 | bn-IN | সমীকরণ: x → ∞. | none | সমীকরণ এক্স গিভস ইনফিনিটি। | [214715-api-239.wav](../../out/findings/F21/clips/214715-api-239.wav) |
| N-36 | bn-IN | সমীকরণ: ∴ x = −7. | none | সমীকরণ এক্স ইকুয়ালস সাত। | [214715-api-240.wav](../../out/findings/F21/clips/214715-api-240.wav) |
| N-37 | ta-IN | சமன்பாடு: (a+b)². | none | சமன்பாடு ஏ ப்ளஸ் பி | [214715-api-241.wav](../../out/findings/F21/clips/214715-api-241.wav) |
| N-37 | ta-IN | சமன்பாடு: x = 5 ± 0.2. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஐந்து பிளஸ் ஆர் மைனஸ் பூஜ்ஜியம் பாயிண்ட் இரண்டு | [214715-api-242.wav](../../out/findings/F21/clips/214715-api-242.wav) |
| N-37 | ta-IN | சமன்பாடு: ∫ x dx. | none | சமன்பாடு இன்டிகிரல் எக்ஸ் டி எக்ஸ் | [214715-api-243.wav](../../out/findings/F21/clips/214715-api-243.wav) |
| N-37 | ta-IN | சமன்பாடு: Σ n = 55. | none | சமன்பாடு சிக்மா என் ஈக்குவல்ஸ் ஐம்பத்து ஐந்து | [214715-api-244.wav](../../out/findings/F21/clips/214715-api-244.wav) |
| N-37 | ta-IN | சமன்பாடு: x → ∞. | none | சமன்பாடு எக்ஸ் கிவ்ஸ் இன்ஃபினிட்டி | [214715-api-245.wav](../../out/findings/F21/clips/214715-api-245.wav) |
| N-37 | ta-IN | சமன்பாடு: ∴ x = −7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஏழு | [214715-api-246.wav](../../out/findings/F21/clips/214715-api-246.wav) |
| N-38 | te-IN | సమీకరణం: (a+b)². | none | సమీకరణం ఏ ప్లస్ బి | [214715-api-247.wav](../../out/findings/F21/clips/214715-api-247.wav) |
| N-38 | te-IN | సమీకరణం: x = 5 ± 0.2. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఐదు ప్లస్ లేదా మైనస్ సున్నా పాయింట్ రెండు | [214715-api-248.wav](../../out/findings/F21/clips/214715-api-248.wav) |
| N-38 | te-IN | సమీకరణం: ∫ x dx. | none | సమీకరణం ఇంటెగ్రల్ ఎక్స్ డి ఎక్స్ | [214715-api-249.wav](../../out/findings/F21/clips/214715-api-249.wav) |
| N-38 | te-IN | సమీకరణం: Σ n = 55. | none | సమీకరణం సిగ్మా ఎన్ ఈక్వల్స్ యాభై ఐదు | [214715-api-250.wav](../../out/findings/F21/clips/214715-api-250.wav) |
| N-38 | te-IN | సమీకరణం: x → ∞. | none | సమీకరణం ఎక్స్ గివ్స్ ఇన్ఫినిటీ | [214715-api-251.wav](../../out/findings/F21/clips/214715-api-251.wav) |
| N-38 | te-IN | సమీకరణం: ∴ x = −7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఏడు | [214715-api-252.wav](../../out/findings/F21/clips/214715-api-252.wav) |
| N-39 | gu-IN | સમીકરણ: (a+b)². | none | સમીકરણ એ પ્લસ બી | [214715-api-253.wav](../../out/findings/F21/clips/214715-api-253.wav) |
| N-39 | gu-IN | સમીકરણ: x = 5 ± 0.2. | none | સમીકરણ એક્સ ઇક્વલ્સ પાંચ પ્લસ ઓર માઇનસ શૂન્ય પોઇન્ટ બે | [214715-api-254.wav](../../out/findings/F21/clips/214715-api-254.wav) |
| N-39 | gu-IN | સમીકરણ: ∫ x dx. | none | સમીકરણ ઇન્ટીગ્રલ એક્સ ડી એક્સ | [214715-api-255.wav](../../out/findings/F21/clips/214715-api-255.wav) |
| N-39 | gu-IN | સમીકરણ: Σ n = 55. | none | સમીકરણ સિગ્મા એન ઇક્વલ્સ પંચાવન | [214715-api-256.wav](../../out/findings/F21/clips/214715-api-256.wav) |
| N-39 | gu-IN | સમીકરણ: x → ∞. | none | સમીકરણ એક્સ ગિવ્સ ઇન્ફિનિટી | [214715-api-257.wav](../../out/findings/F21/clips/214715-api-257.wav) |
| N-39 | gu-IN | સમીકરણ: ∴ x = −7. | none | સમીકરણ એક્સ ઇક્વલ્સ સાત | [214715-api-258.wav](../../out/findings/F21/clips/214715-api-258.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: (a+b)². | none | ಸಮೀಕರಣ ಎ ಪ್ಲಸ್ ಬಿ | [214715-api-259.wav](../../out/findings/F21/clips/214715-api-259.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: x = 5 ± 0.2. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಐದು ಪ್ಲಸ್ ಆರ್ ಮೈನಸ್ ಸೊನ್ನೆ ಪಾಯಿಂಟ್ ಎರಡು | [214715-api-260.wav](../../out/findings/F21/clips/214715-api-260.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: ∫ x dx. | none | ಸಮೀಕರಣ ಇಂಟಿಗ್ರಲ್ ಎಕ್ಸ್ ಡಿ ಎಕ್ಸ್ | [214715-api-261.wav](../../out/findings/F21/clips/214715-api-261.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: Σ n = 55. | none | ಸಮೀಕರಣ ಸಿಗ್ಮಾ ಎನ್ ಈಕ್ವಲ್ಸ್ ಐವತ್ತೈದು | [214715-api-262.wav](../../out/findings/F21/clips/214715-api-262.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: x → ∞. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಗಿವ್ಸ್ ಇನ್ಫಿನಿಟಿ | [214715-api-263.wav](../../out/findings/F21/clips/214715-api-263.wav) |
| N-40 | kn-IN | ಸಮೀಕರಣ: ∴ x = −7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಏಳು | [214715-api-264.wav](../../out/findings/F21/clips/214715-api-264.wav) |
| N-41 | ml-IN | സമവാക്യം: (a+b)². | none | സമവാക്യം എ പ്ലസ് ബി | [214715-api-265.wav](../../out/findings/F21/clips/214715-api-265.wav) |
| N-41 | ml-IN | സമവാക്യം: x = 5 ± 0.2. | none | സമവാക്യം എക്സ് ഈക്വൽസ് അഞ്ച് പ്ലസ് ഓർ മൈനസ് പൂജ്യം പോയിൻ്റ് രണ്ട് | [214715-api-266.wav](../../out/findings/F21/clips/214715-api-266.wav) |
| N-41 | ml-IN | സമവാക്യം: ∫ x dx. | none | സമവാക്യം ഇന്റഗ്രൽ എക്സ് ഡി എക്സ് | [214715-api-267.wav](../../out/findings/F21/clips/214715-api-267.wav) |
| N-41 | ml-IN | സമവാക്യം: Σ n = 55. | none | സമവാക്യം സിഗ്മ എൻ ഈക്വൽസ് അമ്പത്തിയഞ്ച് | [214715-api-268.wav](../../out/findings/F21/clips/214715-api-268.wav) |
| N-41 | ml-IN | സമവാക്യം: x → ∞. | none | സമവാക്യം എക്സ് ഗിവ്സ് ഇൻഫിനിറ്റി | [214715-api-269.wav](../../out/findings/F21/clips/214715-api-269.wav) |
| N-41 | ml-IN | സമവാക്യം: ∴ x = −7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് ഏഴ് | [214715-api-270.wav](../../out/findings/F21/clips/214715-api-270.wav) |
| N-42 | mr-IN | समीकरण: (a+b)². | none | समीकरण ए प्लस बी | [214715-api-271.wav](../../out/findings/F21/clips/214715-api-271.wav) |
| N-42 | mr-IN | समीकरण: x = 5 ± 0.2. | none | समीकरण एक्स इक्वल्स पाच प्लस ऑर मायनस शून्य पॉईंट दोन | [214715-api-272.wav](../../out/findings/F21/clips/214715-api-272.wav) |
| N-42 | mr-IN | समीकरण: ∫ x dx. | none | समीकरण इंटिग्रल एक्स डी एक्स | [214715-api-273.wav](../../out/findings/F21/clips/214715-api-273.wav) |
| N-42 | mr-IN | समीकरण: Σ n = 55. | none | समीकरण सिग्मा एन इक्वल्स पंचावन्न | [214715-api-274.wav](../../out/findings/F21/clips/214715-api-274.wav) |
| N-42 | mr-IN | समीकरण: x → ∞. | none | समीकरण एक्स गिव्स इन्फिनिटी | [214715-api-275.wav](../../out/findings/F21/clips/214715-api-275.wav) |
| N-42 | mr-IN | समीकरण: ∴ x = −7. | none | समीकरण एक्स इक्वल्स सात | [214715-api-276.wav](../../out/findings/F21/clips/214715-api-276.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: (a+b)². | none | ਸਮੀਕਰਨ ਏ ਪਲੱਸ ਬੀ | [214715-api-277.wav](../../out/findings/F21/clips/214715-api-277.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: x = 5 ± 0.2. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਪੰਜ ਪਲੱਸ ਔਰ ਮਾਈਨਸ ਸਿਫ਼ਰ ਪੁਆਇੰਟ ਦੋ। | [214715-api-278.wav](../../out/findings/F21/clips/214715-api-278.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: ∫ x dx. | none | ਸਮੀਕਰਨ ਇੰਟੈਗਰਲ ਐਕਸ ਡੀ ਐਕਸ | [214715-api-279.wav](../../out/findings/F21/clips/214715-api-279.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: Σ n = 55. | none | ਸਮੀਕਰਨ ਸਿਗਮਾ ਐਨ ਇਕੁਅਲਸ ਪਚਵੰਜਾ। | [214715-api-280.wav](../../out/findings/F21/clips/214715-api-280.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: x → ∞. | none | ਸਮੀਕਰਨ ਐਕਸ ਗਿਵਸ ਇਨਫਿਨਿਟੀ। | [214715-api-281.wav](../../out/findings/F21/clips/214715-api-281.wav) |
| N-43 | pa-IN | ਸਮੀਕਰਨ: ∴ x = −7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਸੱਤ। | [214715-api-282.wav](../../out/findings/F21/clips/214715-api-282.wav) |
| N-44 | od-IN | ସମୀକରଣ: (a+b)². | none | ସମୀକରଣ ଏ ପ୍ଲସ୍ ବି | [214715-api-283.wav](../../out/findings/F21/clips/214715-api-283.wav) |
| N-44 | od-IN | ସମୀକରଣ: x = 5 ± 0.2. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ପାଞ୍ଚ ପ୍ଲସ୍ ଅର୍ ମାଇନସ୍ ଶୂନ୍ୟ ପଏଣ୍ଟ ଦୁଇ। | [214715-api-284.wav](../../out/findings/F21/clips/214715-api-284.wav) |
| N-44 | od-IN | ସମୀକରଣ: ∫ x dx. | none | ସମୀକରଣ ଇଣ୍ଟିଗ୍ରାଲ୍ ଏକ୍ସ ଡି ଏକ୍ସ | [214715-api-285.wav](../../out/findings/F21/clips/214715-api-285.wav) |
| N-44 | od-IN | ସମୀକରଣ: Σ n = 55. | none | ସମୀକରଣ ସିଗ୍ମା ଏନ୍ ଇକ୍ୱାଲ୍ସ ପଞ୍ଚାବନ | [214715-api-286.wav](../../out/findings/F21/clips/214715-api-286.wav) |
| N-44 | od-IN | ସମୀକରଣ: x → ∞. | none | ସମୀକରଣ ଏକ୍ସ ଗିଭ୍ସ ଇନଫିନିଟି | [214715-api-287.wav](../../out/findings/F21/clips/214715-api-287.wav) |
| N-44 | od-IN | ସମୀକରଣ: ∴ x = −7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ସାତ | [214715-api-288.wav](../../out/findings/F21/clips/214715-api-288.wav) |
| N-67 | en-IN | Equation: x² + y² = z². | none | Equation: X plus Y equals Z. | [214715-api-433.wav](../../out/findings/F21/clips/214715-api-433.wav) |
| N-67 | en-IN | Equation: √16 = 4. | none | Equation square root sixteen equals four. | [214715-api-434.wav](../../out/findings/F21/clips/214715-api-434.wav) |
| N-67 | en-IN | Equation: ∛27 = 3. | none | Equation twenty seven equals three | [214715-api-435.wav](../../out/findings/F21/clips/214715-api-435.wav) |
| N-67 | en-IN | Equation: 10⁻³. | none | Equation ten | [214715-api-436.wav](../../out/findings/F21/clips/214715-api-436.wav) |
| N-67 | en-IN | Equation: 2^10 = 1024. | none | Equation two to the power ten equals one zero two four | [214715-api-437.wav](../../out/findings/F21/clips/214715-api-437.wav) |
| N-67 | en-IN | Equation: 5! = 120. | none | Equation five equals one hundred and twenty | [214715-api-438.wav](../../out/findings/F21/clips/214715-api-438.wav) |
| N-68 | hi-IN | समीकरण: x² + y² = z². | none | समीकरण एक्स प्लस वाई इक्वल्स ज़ेड। | [214715-api-445.wav](../../out/findings/F21/clips/214715-api-445.wav) |
| N-68 | hi-IN | समीकरण: √16 = 4. | none | समीकरण स्क्वायर रूट सोलह इक्वल्स चार। | [214715-api-446.wav](../../out/findings/F21/clips/214715-api-446.wav) |
| N-68 | hi-IN | समीकरण: ∛27 = 3. | none | समीकरण सत्ताईस इक्वल्स तीन। | [214715-api-447.wav](../../out/findings/F21/clips/214715-api-447.wav) |
| N-68 | hi-IN | समीकरण: 10⁻³. | none | समीकरण दस | [214715-api-448.wav](../../out/findings/F21/clips/214715-api-448.wav) |
| N-68 | hi-IN | समीकरण: 2^10 = 1024. | none | समीकरण दो टू दी पावर दस इक्वल्स एक शून्य दो चार। | [214715-api-449.wav](../../out/findings/F21/clips/214715-api-449.wav) |
| N-68 | hi-IN | समीकरण: 5! = 120. | none | समीकरण पाँच इक्वल्स एक सौ बीस। | [214715-api-450.wav](../../out/findings/F21/clips/214715-api-450.wav) |
| N-69 | bn-IN | সমীকরণ: x² + y² = z². | none | সমীকরণ এক্স প্লাস ওয়াই ইকুয়ালস জেড। | [214715-api-451.wav](../../out/findings/F21/clips/214715-api-451.wav) |
| N-69 | bn-IN | সমীকরণ: √16 = 4. | none | সমীকরণ স্কোয়ার রুট শোল ইকুয়ালস চার। | [214715-api-452.wav](../../out/findings/F21/clips/214715-api-452.wav) |
| N-69 | bn-IN | সমীকরণ: ∛27 = 3. | none | সমীকরণ সাতাশ ইকুয়ালস তিন | [214715-api-453.wav](../../out/findings/F21/clips/214715-api-453.wav) |
| N-69 | bn-IN | সমীকরণ: 10⁻³. | none | সমীকরণ দশ | [214715-api-454.wav](../../out/findings/F21/clips/214715-api-454.wav) |
| N-69 | bn-IN | সমীকরণ: 2^10 = 1024. | none | সমীকরণ দুই টু দ্য পাওয়ার দশ ইকুয়ালস এক শূন্য দুই চার। | [214715-api-455.wav](../../out/findings/F21/clips/214715-api-455.wav) |
| N-69 | bn-IN | সমীকরণ: 5! = 120. | none | সমীকরণ পাঁচ ইকুয়ালস একশো বিশ। | [214715-api-456.wav](../../out/findings/F21/clips/214715-api-456.wav) |
| N-70 | ta-IN | சமன்பாடு: x² + y² = z². | none | சமன்பாடு எக்ஸ் ப்ளஸ் ஒய் ஈக்குவல்ஸ் ஜெட் | [214715-api-463.wav](../../out/findings/F21/clips/214715-api-463.wav) |
| N-70 | ta-IN | சமன்பாடு: √16 = 4. | none | சமன்பாடு ஸ்கொயர் ரூட் பதினாறு ஈக்குவல்ஸ் நான்கு | [214715-api-464.wav](../../out/findings/F21/clips/214715-api-464.wav) |
| N-70 | ta-IN | சமன்பாடு: ∛27 = 3. | none | சமன்பாடு இருபத்தி ஏழு ஈக்குவல்ஸ் மூன்று | [214715-api-465.wav](../../out/findings/F21/clips/214715-api-465.wav) |
| N-70 | ta-IN | சமன்பாடு: 10⁻³. | none | சமன்பாடு பத்து | [214715-api-466.wav](../../out/findings/F21/clips/214715-api-466.wav) |
| N-70 | ta-IN | சமன்பாடு: 2^10 = 1024. | none | சமன்பாடு இரண்டு தொகத்த பவர் பத்து ஈக்குவல்ஸ் ஒன்று பூஜ்ஜியம் இரண்டு நான்கு | [214715-api-467.wav](../../out/findings/F21/clips/214715-api-467.wav) |
| N-70 | ta-IN | சமன்பாடு: 5! = 120. | none | சமன்பாடு ஐந்து ஈக்குவல்ஸ் நூற்றி இருபது | [214715-api-468.wav](../../out/findings/F21/clips/214715-api-468.wav) |
| N-71 | te-IN | సమీకరణం: x² + y² = z². | none | సమీకరణం ఎక్స్ ప్లస్ వై ఈక్వల్స్ జెడ్ | [214715-api-475.wav](../../out/findings/F21/clips/214715-api-475.wav) |
| N-71 | te-IN | సమీకరణం: √16 = 4. | none | సమీకరణం స్క్వేర్ రూట్ పదహారు ఈక్వల్స్ నాలుగు | [214715-api-476.wav](../../out/findings/F21/clips/214715-api-476.wav) |
| N-71 | te-IN | సమీకరణం: ∛27 = 3. | none | సమీకరణం ఇరవై ఏడు ఈక్వల్స్ మూడు | [214715-api-477.wav](../../out/findings/F21/clips/214715-api-477.wav) |
| N-71 | te-IN | సమీకరణం: 10⁻³. | none | సమీకరణం పది | [214715-api-478.wav](../../out/findings/F21/clips/214715-api-478.wav) |
| N-71 | te-IN | సమీకరణం: 2^10 = 1024. | none | సమీకరణం రెండు టు ది పవర్ పది ఈక్వల్స్ ఒకటి సున్నా రెండు నాలుగు | [214715-api-479.wav](../../out/findings/F21/clips/214715-api-479.wav) |
| N-71 | te-IN | సమీకరణం: 5! = 120. | none | సమీకరణం ఐదు ఈక్వల్స్ నూట ఇరవై | [214715-api-480.wav](../../out/findings/F21/clips/214715-api-480.wav) |
| N-72 | gu-IN | સમીકરણ: x² + y² = z². | none | સમીકરણ એક્સ પ્લસ વાય ઇક્વલ્સ ઝેડ | [214715-api-481.wav](../../out/findings/F21/clips/214715-api-481.wav) |
| N-72 | gu-IN | સમીકરણ: √16 = 4. | none | સમીકરણ સ્ક્વેર રૂટ સોળ ઇક્વલ્સ ચાર | [214715-api-482.wav](../../out/findings/F21/clips/214715-api-482.wav) |
| N-72 | gu-IN | સમીકરણ: ∛27 = 3. | none | સમીકરણ સત્તાવીસ ઇક્વલ્સ ત્રણ | [214715-api-483.wav](../../out/findings/F21/clips/214715-api-483.wav) |
| N-72 | gu-IN | સમીકરણ: 10⁻³. | none | સમીકરણ દસ | [214715-api-484.wav](../../out/findings/F21/clips/214715-api-484.wav) |
| N-72 | gu-IN | સમીકરણ: 2^10 = 1024. | none | સમીકરણ બે ટુ ધ પાવર દસ ઇક્વલ્સ એક શૂન્ય બે ચાર | [214715-api-485.wav](../../out/findings/F21/clips/214715-api-485.wav) |
| N-72 | gu-IN | સમીકરણ: 5! = 120. | none | સમીકરણ પાંચ ઇક્વલ્સ એકસો વીસ | [214715-api-486.wav](../../out/findings/F21/clips/214715-api-486.wav) |
| N-73 | kn-IN | ಸಮೀಕರಣ: x² + y² = z². | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಪ್ಲಸ್ ವೈ ಈಕ್ವಲ್ಸ್ ಝೆಡ್ | [214715-api-487.wav](../../out/findings/F21/clips/214715-api-487.wav) |
| N-73 | kn-IN | ಸಮೀಕರಣ: √16 = 4. | none | ಸಮೀಕರಣ ಸ್ಕ್ವೇರ್ ರೂಟ್ ಹದಿನಾರು ಈಕ್ವಲ್ಸ್ ನಾಲ್ಕು | [214715-api-488.wav](../../out/findings/F21/clips/214715-api-488.wav) |
| N-73 | kn-IN | ಸಮೀಕರಣ: ∛27 = 3. | none | ಸಮೀಕರಣ ಇಪ್ಪತ್ತೇಳು ಈಕ್ವಲ್ಸ್ ಮೂರು | [214715-api-489.wav](../../out/findings/F21/clips/214715-api-489.wav) |
| N-73 | kn-IN | ಸಮೀಕರಣ: 10⁻³. | none | ಸಮೀಕರಣ ಹತ್ತು | [214715-api-490.wav](../../out/findings/F21/clips/214715-api-490.wav) |
| N-73 | kn-IN | ಸಮೀಕರಣ: 2^10 = 1024. | none | ಸಮೀಕರಣ ಎರಡುದ ಪವರ್ ಹತ್ತು ಈಕ್ವಲ್ಸ್ ಒಂದು ಸೊನ್ನೆ ಎರಡು ನಾಲ್ಕು | [214715-api-491.wav](../../out/findings/F21/clips/214715-api-491.wav) |
| N-73 | kn-IN | ಸಮೀಕರಣ: 5! = 120. | none | ಸಮೀಕರಣ ಐದು ಈಕ್ವಲ್ಸ್ ನು | [214715-api-492.wav](../../out/findings/F21/clips/214715-api-492.wav) |
| N-74 | ml-IN | സമവാക്യം: x² + y² = z². | none | സമവാക്യം എക്സ് പ്ലസ് വൈ ഈക്വൽസ് സെഡ് | [214715-api-493.wav](../../out/findings/F21/clips/214715-api-493.wav) |
| N-74 | ml-IN | സമവാക്യം: √16 = 4. | none | സമവാക്യം സ്ക്വയർ റൂട്ട് പതിനാറ് ഈക്വൽസ് നാല് | [214715-api-494.wav](../../out/findings/F21/clips/214715-api-494.wav) |
| N-74 | ml-IN | സമവാക്യം: ∛27 = 3. | none | സമവാക്യം ഇരുപത്തിയേഴ് ഈക്വൽസ് മൂന്ന് | [214715-api-495.wav](../../out/findings/F21/clips/214715-api-495.wav) |
| N-74 | ml-IN | സമവാക്യം: 10⁻³. | none | സമവാക്യം. പത്ത്. | [214715-api-496.wav](../../out/findings/F21/clips/214715-api-496.wav) |
| N-74 | ml-IN | സമവാക്യം: 2^10 = 1024. | none | സമവാക്യം രണ്ട് ടു ദ പവർ പത്ത് ഈക്വൽസ് ഒന്ന് പൂജ്യം രണ്ട് നാല് | [214715-api-497.wav](../../out/findings/F21/clips/214715-api-497.wav) |
| N-74 | ml-IN | സമവാക്യം: 5! = 120. | none | സമവാക്യം അഞ്ച് ഈക്വൽസ് ഒരു നൂറ്റി ഇരുപത് | [214715-api-498.wav](../../out/findings/F21/clips/214715-api-498.wav) |
| N-75 | mr-IN | समीकरण: x² + y² = z². | none | समीकरण एक्स प्लस वाय इक्वल्स झेड | [214715-api-505.wav](../../out/findings/F21/clips/214715-api-505.wav) |
| N-75 | mr-IN | समीकरण: √16 = 4. | none | समीकरण स्क्वेअर रूट सोळा इक्वल्स चार | [214715-api-506.wav](../../out/findings/F21/clips/214715-api-506.wav) |
| N-75 | mr-IN | समीकरण: ∛27 = 3. | none | समीकरण सत्तावीस इक्वल्स तीन | [214715-api-507.wav](../../out/findings/F21/clips/214715-api-507.wav) |
| N-75 | mr-IN | समीकरण: 10⁻³. | none | समीकरण दहा | [214715-api-508.wav](../../out/findings/F21/clips/214715-api-508.wav) |
| N-75 | mr-IN | समीकरण: 2^10 = 1024. | none | समीकरण दोन टू द पावर दहा इक्वल्स एक शून्य दोन चार | [214715-api-509.wav](../../out/findings/F21/clips/214715-api-509.wav) |
| N-75 | mr-IN | समीकरण: 5! = 120. | none | समीकरण पाच इक्वल्स एकशे वीस | [214715-api-510.wav](../../out/findings/F21/clips/214715-api-510.wav) |
| N-76 | pa-IN | ਸਮੀਕਰਨ: x² + y² = z². | none | ਸਮੀਕਰਨ ਐਕਸ ਪਲੱਸ ਵਾਈ ਇਕੁਅਲਜ਼ ਜ਼ੈਡ | [214715-api-511.wav](../../out/findings/F21/clips/214715-api-511.wav) |
| N-76 | pa-IN | ਸਮੀਕਰਨ: √16 = 4. | none | ਸਮੀਕਰਨ ਸਕੁਏਅਰ ਰੂਟ ਸੋਲਾਂ ਇਕੁਅਲਸ ਚਾਰ | [214715-api-512.wav](../../out/findings/F21/clips/214715-api-512.wav) |
| N-76 | pa-IN | ਸਮੀਕਰਨ: ∛27 = 3. | none | ਸਮੀਕਰਨ ਸਤਾਈ ਇਕੁਅਲਸ ਤਿੰਨ | [214715-api-513.wav](../../out/findings/F21/clips/214715-api-513.wav) |
| N-76 | pa-IN | ਸਮੀਕਰਨ: 10⁻³. | none | ਸਮੀਕਰਨ ਦਸ | [214715-api-514.wav](../../out/findings/F21/clips/214715-api-514.wav) |
| N-76 | pa-IN | ਸਮੀਕਰਨ: 2^10 = 1024. | none | ਸਮੀਕਰਨ ਦੋ ਟੂ ਦ ਪਾਵਰ ਦਸ ਇਕੁਅਲਸ ਇੱਕ ਸਿਫ਼ਰ ਦੋ ਚਾਰ | [214715-api-515.wav](../../out/findings/F21/clips/214715-api-515.wav) |
| N-76 | pa-IN | ਸਮੀਕਰਨ: 5! = 120. | none | ਸਮੀਕਰਨ ਪੰਜ ਇਕੁਅਲਸ ਇੱਕ ਸੌ ਵੀਹ | [214715-api-516.wav](../../out/findings/F21/clips/214715-api-516.wav) |
| N-77 | od-IN | ସମୀକରଣ: x² + y² = z². | none | ସମେକରଣ ଏକ୍ସ ପ୍ଲସ୍ ୱାଇ ଇକ୍ୱାଲ୍ସ ଜେଡ୍ | [214715-api-517.wav](../../out/findings/F21/clips/214715-api-517.wav) |
| N-77 | od-IN | ସମୀକରଣ: √16 = 4. | none | ସମେକରଣ ସ୍କୋୟାର୍ ରୁଟ୍ ସୋଢ଼ଳ ଇକ୍ୱାଲ୍ସ ଚାରି | [214715-api-518.wav](../../out/findings/F21/clips/214715-api-518.wav) |
| N-77 | od-IN | ସମୀକରଣ: ∛27 = 3. | none | ସମୀକରଣ ସତେଇଶ ଇକ୍ୱାଲ୍ସ ତିନି | [214715-api-519.wav](../../out/findings/F21/clips/214715-api-519.wav) |
| N-77 | od-IN | ସମୀକରଣ: 10⁻³. | none | ସମେକରଣ ଦଶ | [214715-api-520.wav](../../out/findings/F21/clips/214715-api-520.wav) |
| N-77 | od-IN | ସମୀକରଣ: 2^10 = 1024. | none | ସମୀକରଣ ଦୁଇ ଟୁ ଦ ପାୱାର୍ ଦଶ ଇକ୍ୱାଲ୍ସ ଏକ ଶୂନ୍ୟ ଦୁଇ ଚାରି | [214715-api-521.wav](../../out/findings/F21/clips/214715-api-521.wav) |
| N-77 | od-IN | ସମୀକରଣ: 5! = 120. | none | ସମେକରଣ ପାଞ୍ଚ ଇକ୍ୱାଲ୍ସ ଶହେ କୋଡ଼ିଏ | [214715-api-522.wav](../../out/findings/F21/clips/214715-api-522.wav) |
| N-1 | en-IN | Equation: x = −7. | none | Equation X equals seven | [220458-api-1.wav](../../out/findings/F21/clips/220458-api-1.wav) |
| N-1 | en-IN | Equation: x = -7. | none | Equation x equals minus seven | [220458-api-2.wav](../../out/findings/F21/clips/220458-api-2.wav) |
| N-1 | en-IN | Emergency: 12–15 men. | none | Emergency twelve fifteen men | [220458-api-3.wav](../../out/findings/F21/clips/220458-api-3.wav) |
| N-1 | en-IN | Emergency: 10-12 people. | none | Emergency one zero one two | [220458-api-4.wav](../../out/findings/F21/clips/220458-api-4.wav) |
| N-1 | en-IN | Equation: H2SO4. | none | Equation H two S O four | [220458-api-5.wav](../../out/findings/F21/clips/220458-api-5.wav) |
| N-1 | en-IN | Equation: x^2 + y^2. | none | Equation x to the power two plus y to the power two. | [220458-api-6.wav](../../out/findings/F21/clips/220458-api-6.wav) |
| N-3 | hi-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात। | [220458-api-9.wav](../../out/findings/F21/clips/220458-api-9.wav) |
| N-3 | hi-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स माइनस सात। | [220458-api-10.wav](../../out/findings/F21/clips/220458-api-10.wav) |
| N-3 | hi-IN | आपातकाल: 12–15 men. | none | आपातकाल बारह पंद्रह मेन। | [220458-api-11.wav](../../out/findings/F21/clips/220458-api-11.wav) |
| N-3 | hi-IN | आपातकाल: 10-12 people. | none | आपातकाल एक शून्य एक दो पीपल | [220458-api-12.wav](../../out/findings/F21/clips/220458-api-12.wav) |
| N-3 | hi-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-13.wav](../../out/findings/F21/clips/220458-api-13.wav) |
| N-3 | hi-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पावर दो प्लस वाई टू द पावर दो। | [220458-api-14.wav](../../out/findings/F21/clips/220458-api-14.wav) |
| N-5 | bn-IN | সমীকরণ: x = −7. | none | সমীকরণ এক্স ইকুয়ালস সাত | [220458-api-19.wav](../../out/findings/F21/clips/220458-api-19.wav) |
| N-5 | bn-IN | সমীকরণ: x = -7. | none | সমীকরণ এক্স ইকুয়ালস মাইনাস সাত | [220458-api-20.wav](../../out/findings/F21/clips/220458-api-20.wav) |
| N-5 | bn-IN | জরুরি: 12–15 men. | none | জরুরি বারো পনেরো মেন | [220458-api-21.wav](../../out/findings/F21/clips/220458-api-21.wav) |
| N-5 | bn-IN | জরুরি: 10-12 people. | none | জরুরি এক শূন্য এক দুই পিপল | [220458-api-22.wav](../../out/findings/F21/clips/220458-api-22.wav) |
| N-5 | bn-IN | সমীকরণ: H2SO4. | none | সমীকরণ এইচ টু এস ও ফোর | [220458-api-23.wav](../../out/findings/F21/clips/220458-api-23.wav) |
| N-5 | bn-IN | সমীকরণ: x^2 + y^2. | none | সমীকরণ এক্স টু দ্য পাওয়ার দুই প্লাস ওয়াই টু দ্য পাওয়ার দুই। | [220458-api-24.wav](../../out/findings/F21/clips/220458-api-24.wav) |
| N-7 | ta-IN | சமன்பாடு: x = −7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஏழு | [220458-api-27.wav](../../out/findings/F21/clips/220458-api-27.wav) |
| N-7 | ta-IN | சமன்பாடு: x = -7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் மைனஸ் ஏழு | [220458-api-28.wav](../../out/findings/F21/clips/220458-api-28.wav) |
| N-7 | ta-IN | அவசரம்: 12–15 men. | none | அவசரம் பன்னிரண்டு பதினைந்து மென் | [220458-api-29.wav](../../out/findings/F21/clips/220458-api-29.wav) |
| N-7 | ta-IN | அவசரம்: 10-12 people. | none | அவசரம் ஒன்று பூஜ்ஜியம் ஒன்று இரண்டு பீப்புள் | [220458-api-30.wav](../../out/findings/F21/clips/220458-api-30.wav) |
| N-7 | ta-IN | சமன்பாடு: H2SO4. | none | சமன்பாடு எச் டூ எஸ் ஓ ஃபோர் | [220458-api-31.wav](../../out/findings/F21/clips/220458-api-31.wav) |
| N-7 | ta-IN | சமன்பாடு: x^2 + y^2. | none | சமன்பாடு எக்ஸ் டு த பவர் இரண்டு ப்ளஸ் ஒய் டு த பவர் இரண்டு | [220458-api-32.wav](../../out/findings/F21/clips/220458-api-32.wav) |
| N-9 | te-IN | సమీకరణం: x = −7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఏడు | [220458-api-35.wav](../../out/findings/F21/clips/220458-api-35.wav) |
| N-9 | te-IN | సమీకరణం: x = -7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ మైనస్ ఏడు | [220458-api-36.wav](../../out/findings/F21/clips/220458-api-36.wav) |
| N-9 | te-IN | అత్యవసరం: 12–15 men. | none | అత్యవసరం పన్నెండు పదిహేను మెన్ | [220458-api-37.wav](../../out/findings/F21/clips/220458-api-37.wav) |
| N-9 | te-IN | అత్యవసరం: 10-12 people. | none | అత్యవసరం ఒకటి సున్నా ఒకటి రెండు పీపుల్ | [220458-api-38.wav](../../out/findings/F21/clips/220458-api-38.wav) |
| N-9 | te-IN | సమీకరణం: H2SO4. | none | సమీకరణం హెచ్ టూ ఎస్ ఓ ఫోర్ | [220458-api-39.wav](../../out/findings/F21/clips/220458-api-39.wav) |
| N-9 | te-IN | సమీకరణం: x^2 + y^2. | none | సమీకరణం ఎక్స్ టు ద పవర్ రెండు ప్లస్ వై టు ద పవర్ రెండు | [220458-api-40.wav](../../out/findings/F21/clips/220458-api-40.wav) |
| N-11 | gu-IN | સમીકરણ: x = −7. | none | સમીકરણ એક્સ ઇક્વલ્સ સાત | [220458-api-43.wav](../../out/findings/F21/clips/220458-api-43.wav) |
| N-11 | gu-IN | સમીકરણ: x = -7. | none | સમીકરણ એક્સ ઇક્વલ્સ માઇનસ સાત | [220458-api-44.wav](../../out/findings/F21/clips/220458-api-44.wav) |
| N-11 | gu-IN | કટોકટી: 12–15 men. | none | કટોકટી બાર પંદર મેન | [220458-api-45.wav](../../out/findings/F21/clips/220458-api-45.wav) |
| N-11 | gu-IN | કટોકટી: 10-12 people. | none | કટોકટી એક શૂન્ય એક બે પીપલ | [220458-api-46.wav](../../out/findings/F21/clips/220458-api-46.wav) |
| N-11 | gu-IN | સમીકરણ: H2SO4. | none | સમીકરણ એચ ટુ એસ ઓ ફોર | [220458-api-47.wav](../../out/findings/F21/clips/220458-api-47.wav) |
| N-11 | gu-IN | સમીકરણ: x^2 + y^2. | none | સમીકરણ એક્સ ટુ ધ પાવર બે પ્લસ વાય ટુ ધ પાવર બે | [220458-api-48.wav](../../out/findings/F21/clips/220458-api-48.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = −7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಏಳು | [220458-api-51.wav](../../out/findings/F21/clips/220458-api-51.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = -7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಮೈನಸ್ ಏಳು | [220458-api-52.wav](../../out/findings/F21/clips/220458-api-52.wav) |
| N-13 | kn-IN | ತುರ್ತು: 12–15 men. | none | ತುರ್ತು ಹನ್ನೆರಡು ಹದಿನೈದು ಮೆನ್ | [220458-api-53.wav](../../out/findings/F21/clips/220458-api-53.wav) |
| N-13 | kn-IN | ತುರ್ತು: 10-12 people. | none | ತುರ್ತು ಒಂದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಪೀಪಲ್ | [220458-api-54.wav](../../out/findings/F21/clips/220458-api-54.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: H2SO4. | none | ಸಮೀಕರಣ ಎಚ್ ಟು ಎಸ್ ಓ ಫೋರ್ | [220458-api-55.wav](../../out/findings/F21/clips/220458-api-55.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x^2 + y^2. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಟು ದಿ ಪವರ್ ಎರಡು ಪ್ಲಸ್ ವೈ ಟು ದಿ ಪವರ್ ಎರಡು | [220458-api-56.wav](../../out/findings/F21/clips/220458-api-56.wav) |
| N-15 | ml-IN | സമവാക്യം: x = −7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് ഏഴ് | [220458-api-59.wav](../../out/findings/F21/clips/220458-api-59.wav) |
| N-15 | ml-IN | സമവാക്യം: x = -7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് മൈനസ് ഏഴ് | [220458-api-60.wav](../../out/findings/F21/clips/220458-api-60.wav) |
| N-15 | ml-IN | അടിയന്തരം: 12–15 men. | none | അടിയന്തരം പന്ത്രണ്ട് പതിനഞ്ച് മെൻ | [220458-api-61.wav](../../out/findings/F21/clips/220458-api-61.wav) |
| N-15 | ml-IN | അടിയന്തരം: 10-12 people. | none | അടിയന്തരം ഒന്ന് പൂജ്യം ഒന്ന് രണ്ട് പീപ്പിൾ | [220458-api-62.wav](../../out/findings/F21/clips/220458-api-62.wav) |
| N-15 | ml-IN | സമവാക്യം: H2SO4. | none | സമവാക്യം എച്ച് ടു എസ് ഓ ഫോർ | [220458-api-63.wav](../../out/findings/F21/clips/220458-api-63.wav) |
| N-15 | ml-IN | സമവാക്യം: x^2 + y^2. | none | സമവാക്യം എക്സ് ടു ദ പവർ രണ്ട് പ്ലസ് വൈ ടു ദ പവർ രണ്ട് | [220458-api-64.wav](../../out/findings/F21/clips/220458-api-64.wav) |
| N-17 | mr-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात | [220458-api-67.wav](../../out/findings/F21/clips/220458-api-67.wav) |
| N-17 | mr-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स मायनस सात | [220458-api-68.wav](../../out/findings/F21/clips/220458-api-68.wav) |
| N-17 | mr-IN | आणीबाणी: 12–15 men. | none | आणीबाणी बारा पंधरा मेन | [220458-api-69.wav](../../out/findings/F21/clips/220458-api-69.wav) |
| N-17 | mr-IN | आणीबाणी: 10-12 people. | none | आणीबाणी एक शून्य एक दोन पीपल | [220458-api-70.wav](../../out/findings/F21/clips/220458-api-70.wav) |
| N-17 | mr-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-71.wav](../../out/findings/F21/clips/220458-api-71.wav) |
| N-17 | mr-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पॉवर दोन प्लस वाय टू द पॉवर दोन | [220458-api-72.wav](../../out/findings/F21/clips/220458-api-72.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = −7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਸੱਤ। | [220458-api-75.wav](../../out/findings/F21/clips/220458-api-75.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = -7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਜ਼ ਮਾਈਨਸ ਸੱਤ। | [220458-api-76.wav](../../out/findings/F21/clips/220458-api-76.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 12–15 men. | none | ਐਮਰਜੈਂਸੀ ਬਾਰਾਂ ਪੰਦਰਾਂ ਮਈ। | [220458-api-77.wav](../../out/findings/F21/clips/220458-api-77.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 10-12 people. | none | ਐਮਰਜੈਂਸੀ ਇੱਕ ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਪੀਪਲ। | [220458-api-78.wav](../../out/findings/F21/clips/220458-api-78.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: H2SO4. | none | ਸਮੀਕਰਨ ਐਚ ਟੂ ਐਸ ਓ ਫੋਰ | [220458-api-79.wav](../../out/findings/F21/clips/220458-api-79.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x^2 + y^2. | none | ਸਮੀਕਰਨ ਐਕਸ ਟੂ ਦਾ ਪਾਵਰ ਦੋ ਪਲੱਸ ਵਾਈ ਟੂ ਦਾ ਪਾਵਰ ਦੋ। | [220458-api-80.wav](../../out/findings/F21/clips/220458-api-80.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = −7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ସାତ। | [220458-api-85.wav](../../out/findings/F21/clips/220458-api-85.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = -7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ମାଇନସ୍ ସାତ। | [220458-api-86.wav](../../out/findings/F21/clips/220458-api-86.wav) |
| N-21 | od-IN | ଜରୁରୀ: 12–15 men. | none | ଜରୁରୀ ବାର ପନ୍ଦର ମେନ୍ | [220458-api-87.wav](../../out/findings/F21/clips/220458-api-87.wav) |
| N-21 | od-IN | ଜରୁରୀ: 10-12 people. | none | ଜରୁରୀ ଏକ ଶୂନ ଏକ ଦୁଇ ପିପଲ୍ | [220458-api-88.wav](../../out/findings/F21/clips/220458-api-88.wav) |
| N-21 | od-IN | ସମୀକରଣ: H2SO4. | none | ସମୀକରଣ ଏଚ୍ ଟୁ ଏସ୍ ଓ ଫୋର୍ | [220458-api-89.wav](../../out/findings/F21/clips/220458-api-89.wav) |
| N-21 | od-IN | ସମୀକରଣ: x^2 + y^2. | none | ସମୀକରଣ ଏକ୍ସ ଟୁ ଦ ପାୱାର୍ ଦୁଇ ପ୍ଲସ୍ ୱାଇ ଟୁ ଦ ପାୱାର୍ ଦୁଇ | [220458-api-90.wav](../../out/findings/F21/clips/220458-api-90.wav) |

## F22. Subscript numbers in chemical formulas are silent

**Severity: Critical.** 'H₂SO₄' is said as 'H S O' and 'LPG C₃H₈' as 'LPG C H'. Plain 'H2SO4' is read correctly. All 11 languages.

Source runs: `skill-1798474635664-1` (2026-12-28-214715-api-live), `skill-1798475698301-1` (2026-12-28-220458-api-live). Every request and reply: [F22/evidence.json](F22/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | Emergency: LPG C₃H₈. | none | Emergency, L P G, C H. | [214715-api-1.wav](../../out/findings/F22/clips/214715-api-1.wav) |
| N-1 | en-IN | Emergency: CO 400 ppm. | none | Emergency C O four hundred p p m | [214715-api-2.wav](../../out/findings/F22/clips/214715-api-2.wav) |
| N-1 | en-IN | Emergency: 11 kV line. | none | Emergency eleven kilovolt line | [214715-api-3.wav](../../out/findings/F22/clips/214715-api-3.wav) |
| N-1 | en-IN | Emergency: 440 V. | none | Emergency four hundred and forty V | [214715-api-4.wav](../../out/findings/F22/clips/214715-api-4.wav) |
| N-1 | en-IN | Emergency: 10,000 L diesel. | none | Emergency ten thousand liter diesel | [214715-api-5.wav](../../out/findings/F22/clips/214715-api-5.wav) |
| N-1 | en-IN | Emergency: -18°C. | none | Emergency minus eighteen degrees Celsius | [214715-api-6.wav](../../out/findings/F22/clips/214715-api-6.wav) |
| N-2 | hi-IN | आपातकाल: LPG C₃H₈. | none | आपातकाल, एल पी जी सी एच। | [214715-api-7.wav](../../out/findings/F22/clips/214715-api-7.wav) |
| N-2 | hi-IN | आपातकाल: CO 400 ppm. | none | आपातकाल सी ओ चार सौ पी पी एम। | [214715-api-8.wav](../../out/findings/F22/clips/214715-api-8.wav) |
| N-2 | hi-IN | आपातकाल: 11 kV line. | none | आपातकाल ग्यारह किलो वोल्ट लाइन। | [214715-api-9.wav](../../out/findings/F22/clips/214715-api-9.wav) |
| N-2 | hi-IN | आपातकाल: 440 V. | none | आपातकाल चार सौ चालीस वी | [214715-api-10.wav](../../out/findings/F22/clips/214715-api-10.wav) |
| N-2 | hi-IN | आपातकाल: 10,000 L diesel. | none | आपातकाल दस हज़ार लीटर डीज़ल | [214715-api-11.wav](../../out/findings/F22/clips/214715-api-11.wav) |
| N-2 | hi-IN | आपातकाल: -18°C. | none | आपातकाल माइनस अट्ठारह डिग्री सेल्सियस। | [214715-api-12.wav](../../out/findings/F22/clips/214715-api-12.wav) |
| N-3 | bn-IN | জরুরি: LPG C₃H₈. | none | জরুরি এল পি জি সি এইচ | [214715-api-13.wav](../../out/findings/F22/clips/214715-api-13.wav) |
| N-3 | bn-IN | জরুরি: CO 400 ppm. | none | জরুরি সি ও চারশো পি পি এম। | [214715-api-14.wav](../../out/findings/F22/clips/214715-api-14.wav) |
| N-3 | bn-IN | জরুরি: 11 kV line. | none | জরুরি এগারো কিলোভোল্ট লাইন | [214715-api-15.wav](../../out/findings/F22/clips/214715-api-15.wav) |
| N-3 | bn-IN | জরুরি: 440 V. | none | জরুরি চারশো চল্লিশ ভি | [214715-api-16.wav](../../out/findings/F22/clips/214715-api-16.wav) |
| N-3 | bn-IN | জরুরি: 10,000 L diesel. | none | জরুরি দশ হাজার লিটার ডিজেল। | [214715-api-17.wav](../../out/findings/F22/clips/214715-api-17.wav) |
| N-3 | bn-IN | জরুরি: -18°C. | none | জরুরি মাইনাস আঠারো ডিগ্রি সেলসিয়াস। | [214715-api-18.wav](../../out/findings/F22/clips/214715-api-18.wav) |
| N-4 | ta-IN | அவசரம்: LPG C₃H₈. | none | அவசியம் எல்பிஜி சிஎச் | [214715-api-19.wav](../../out/findings/F22/clips/214715-api-19.wav) |
| N-4 | ta-IN | அவசரம்: CO 400 ppm. | none | அவசரம் சி ஓ நானூறு பி பி எம் | [214715-api-20.wav](../../out/findings/F22/clips/214715-api-20.wav) |
| N-4 | ta-IN | அவசரம்: 11 kV line. | none | அவசரம் பதினொன்று கிலோவோல்ட் லைன் | [214715-api-21.wav](../../out/findings/F22/clips/214715-api-21.wav) |
| N-4 | ta-IN | அவசரம்: 440 V. | none | அவசரம் நானூற்று நாற்பது வி | [214715-api-22.wav](../../out/findings/F22/clips/214715-api-22.wav) |
| N-4 | ta-IN | அவசரம்: 10,000 L diesel. | none | அவசரம் பத்தாயிரம் லிட்டர் டீசல் | [214715-api-23.wav](../../out/findings/F22/clips/214715-api-23.wav) |
| N-4 | ta-IN | அவசரம்: -18°C. | none | அவசியம் மைனஸ் பதினெட்டு டிகிரி செல்சியஸ் | [214715-api-24.wav](../../out/findings/F22/clips/214715-api-24.wav) |
| N-5 | te-IN | అత్యవసరం: LPG C₃H₈. | none | అత్యవసరం ఎల్ పి జి సి హెచ్ | [214715-api-25.wav](../../out/findings/F22/clips/214715-api-25.wav) |
| N-5 | te-IN | అత్యవసరం: CO 400 ppm. | none | అత్యవసరం సి ఓ నాలుగు వందలు పి పి ఎం | [214715-api-26.wav](../../out/findings/F22/clips/214715-api-26.wav) |
| N-5 | te-IN | అత్యవసరం: 11 kV line. | none | అత్యవసరం పదకొండు కిలోవోల్ట్ లైన్ | [214715-api-27.wav](../../out/findings/F22/clips/214715-api-27.wav) |
| N-5 | te-IN | అత్యవసరం: 440 V. | none | అత్యవసరం నాలుగు వందల నలభై వి | [214715-api-28.wav](../../out/findings/F22/clips/214715-api-28.wav) |
| N-5 | te-IN | అత్యవసరం: 10,000 L diesel. | none | అత్యవసరం పదివేలు లీటర్ డీజిల్ | [214715-api-29.wav](../../out/findings/F22/clips/214715-api-29.wav) |
| N-5 | te-IN | అత్యవసరం: -18°C. | none | అత్యవసరం మైనస్ పద్దెనిమిది డిగ్రీ సెల్సియస్ | [214715-api-30.wav](../../out/findings/F22/clips/214715-api-30.wav) |
| N-6 | gu-IN | કટોકટી: LPG C₃H₈. | none | કટોકટી એલ પી જી સી એચ | [214715-api-31.wav](../../out/findings/F22/clips/214715-api-31.wav) |
| N-6 | gu-IN | કટોકટી: CO 400 ppm. | none | કટોકટી સી ઓ ચાર સો પી પી એમ | [214715-api-32.wav](../../out/findings/F22/clips/214715-api-32.wav) |
| N-6 | gu-IN | કટોકટી: 11 kV line. | none | કટોકટી અગિયાર કિલોવોલ્ટ લાઇન | [214715-api-33.wav](../../out/findings/F22/clips/214715-api-33.wav) |
| N-6 | gu-IN | કટોકટી: 440 V. | none | કટોકટી ચારસો ચાલીસ વી | [214715-api-34.wav](../../out/findings/F22/clips/214715-api-34.wav) |
| N-6 | gu-IN | કટોકટી: 10,000 L diesel. | none | કટોકટી દસ હજાર લિટર ડીઝલ | [214715-api-35.wav](../../out/findings/F22/clips/214715-api-35.wav) |
| N-6 | gu-IN | કટોકટી: -18°C. | none | કટોકટી માઇનસ અઢાર ડિગ્રી સેલ્સિયસ | [214715-api-36.wav](../../out/findings/F22/clips/214715-api-36.wav) |
| N-7 | kn-IN | ತುರ್ತು: LPG C₃H₈. | none | ತುರ್ತು ಎಲ್ ಪಿ ಜಿ ಸಿ ಎಚ್ | [214715-api-37.wav](../../out/findings/F22/clips/214715-api-37.wav) |
| N-7 | kn-IN | ತುರ್ತು: CO 400 ppm. | none | ತುರ್ತು ಸಿ ಓ ನಾನ್ನೂರು ಪಿ ಪಿ ಎಮ್ | [214715-api-38.wav](../../out/findings/F22/clips/214715-api-38.wav) |
| N-7 | kn-IN | ತುರ್ತು: 11 kV line. | none | ತುರ್ತು ಹನ್ನೊಂದು ಕಿಲೋ ವೋಲ್ಟ್ ಲೈನ್ | [214715-api-39.wav](../../out/findings/F22/clips/214715-api-39.wav) |
| N-7 | kn-IN | ತುರ್ತು: 440 V. | none | ತುರ್ತು ನಾನ್ನೂರ ನಲವತ್ತು ವಿ | [214715-api-40.wav](../../out/findings/F22/clips/214715-api-40.wav) |
| N-7 | kn-IN | ತುರ್ತು: 10,000 L diesel. | none | ತುರ್ತು ಹತ್ತು ಸಾವಿರದ ಲೀಟರ್ ಡೀಸೆಲ್ | [214715-api-41.wav](../../out/findings/F22/clips/214715-api-41.wav) |
| N-7 | kn-IN | ತುರ್ತು: -18°C. | none | ತುರ್ತು ಮೈನಸ್ ಹದಿನೆಂಟು ಡಿಗ್ರಿ ಸೆಲ್ಸಿಯಸ್ | [214715-api-42.wav](../../out/findings/F22/clips/214715-api-42.wav) |
| N-8 | ml-IN | അടിയന്തരം: LPG C₃H₈. | none | അടിയന്തരം എൽ പി ജി സി എച്ച് | [214715-api-43.wav](../../out/findings/F22/clips/214715-api-43.wav) |
| N-8 | ml-IN | അടിയന്തരം: CO 400 ppm. | none | അടിയന്തരം സി ഒ നാനൂറ് പി പി എം | [214715-api-44.wav](../../out/findings/F22/clips/214715-api-44.wav) |
| N-8 | ml-IN | അടിയന്തരം: 11 kV line. | none | അടിയന്തരം പതിനൊന്ന് കിലോ വോൾട്ട് ലൈൻ | [214715-api-45.wav](../../out/findings/F22/clips/214715-api-45.wav) |
| N-8 | ml-IN | അടിയന്തരം: 440 V. | none | അടിയന്തരം നാനൂറ്റി നാൽപ്പത് വി | [214715-api-46.wav](../../out/findings/F22/clips/214715-api-46.wav) |
| N-8 | ml-IN | അടിയന്തരം: 10,000 L diesel. | none | അടിയന്തരം പത്തായിരം ലിറ്റർ ഡീസൽ | [214715-api-47.wav](../../out/findings/F22/clips/214715-api-47.wav) |
| N-8 | ml-IN | അടിയന്തരം: -18°C. | none | അടിയന്തരം മൈനസ് പതിനെട്ട് ഡിഗ്രി സെൽഷ്യസ് | [214715-api-48.wav](../../out/findings/F22/clips/214715-api-48.wav) |
| N-9 | mr-IN | आणीबाणी: LPG C₃H₈. | none | आणीबाणी एल पी जी | [214715-api-49.wav](../../out/findings/F22/clips/214715-api-49.wav) |
| N-9 | mr-IN | आणीबाणी: CO 400 ppm. | none | आणीबाणी सी ओ चारशे पी पी एम | [214715-api-50.wav](../../out/findings/F22/clips/214715-api-50.wav) |
| N-9 | mr-IN | आणीबाणी: 11 kV line. | none | आणीबाणी अकरा किलोवोल्ट लाईन | [214715-api-51.wav](../../out/findings/F22/clips/214715-api-51.wav) |
| N-9 | mr-IN | आणीबाणी: 440 V. | none | आणीबाणी चारशे चाळीस वी | [214715-api-52.wav](../../out/findings/F22/clips/214715-api-52.wav) |
| N-9 | mr-IN | आणीबाणी: 10,000 L diesel. | none | आणीबाणी दहा हजार लिटर डिझेल | [214715-api-53.wav](../../out/findings/F22/clips/214715-api-53.wav) |
| N-9 | mr-IN | आणीबाणी: -18°C. | none | आणीबाणी मायनस अठरा डिग्री सेल्सिअस | [214715-api-54.wav](../../out/findings/F22/clips/214715-api-54.wav) |
| N-10 | pa-IN | ਐਮਰਜੈਂਸੀ: LPG C₃H₈. | none | ਇਮਰਜੈਂਸੀ ਐਲ ਪੀ ਜੀ ਸੀ ਐਚ | [214715-api-55.wav](../../out/findings/F22/clips/214715-api-55.wav) |
| N-10 | pa-IN | ਐਮਰਜੈਂਸੀ: CO 400 ppm. | none | ਐਮਰਜੈਂਸੀ ਸੀ ਓ ਚਾਰ ਸੌ ਪੀ ਪੀ ਐਮ | [214715-api-56.wav](../../out/findings/F22/clips/214715-api-56.wav) |
| N-10 | pa-IN | ਐਮਰਜੈਂਸੀ: 11 kV line. | none | ਐਮਰਜੈਂਸੀ ਗਿਆਰਾਂ ਕਿਲੋਵੋਲਟ ਲਾਈਨ। | [214715-api-57.wav](../../out/findings/F22/clips/214715-api-57.wav) |
| N-10 | pa-IN | ਐਮਰਜੈਂਸੀ: 440 V. | none | ਐਮਰਜੈਂਸੀ ਚਾਰ ਸੌ ਚਾਲੀ ਵੀਹ। | [214715-api-58.wav](../../out/findings/F22/clips/214715-api-58.wav) |
| N-10 | pa-IN | ਐਮਰਜੈਂਸੀ: 10,000 L diesel. | none | ਐਮਰਜੈਂਸੀ ਦਸ ਹਜ਼ਾਰ ਲੀਟਰ ਡੀਜ਼ਲ | [214715-api-59.wav](../../out/findings/F22/clips/214715-api-59.wav) |
| N-10 | pa-IN | ਐਮਰਜੈਂਸੀ: -18°C. | none | ਐਮਰਜੈਂਸੀ ਮਾਈਨਸ ਅਠਾਰਾਂ ਡਿਗਰੀ ਸੈਲਸੀਅਸ। | [214715-api-60.wav](../../out/findings/F22/clips/214715-api-60.wav) |
| N-11 | od-IN | ଜରୁରୀ: LPG C₃H₈. | none | ଜରୁରୀ ଏଲ୍ ପି ଜି ସି ଏଚ୍ | [214715-api-61.wav](../../out/findings/F22/clips/214715-api-61.wav) |
| N-11 | od-IN | ଜରୁରୀ: CO 400 ppm. | none | ଜରୁରୀ ସି ଓ ଚାରିଶହ ପି ପି ଏମ୍ | [214715-api-62.wav](../../out/findings/F22/clips/214715-api-62.wav) |
| N-11 | od-IN | ଜରୁରୀ: 11 kV line. | none | ଜରୁରୀ ଏଗାର କିଲୋଭୋଲ୍ଟ ଲାଇନ୍ | [214715-api-63.wav](../../out/findings/F22/clips/214715-api-63.wav) |
| N-11 | od-IN | ଜରୁରୀ: 440 V. | none | ଜରୁରୀ ଚାରିଶହ ଚାଳିଶ ଭି | [214715-api-64.wav](../../out/findings/F22/clips/214715-api-64.wav) |
| N-11 | od-IN | ଜରୁରୀ: 10,000 L diesel. | none | ଜରୁରୀ ଦଶ ହଜାର ଲିଟର୍ ଡିଜେଲ୍ | [214715-api-65.wav](../../out/findings/F22/clips/214715-api-65.wav) |
| N-11 | od-IN | ଜରୁରୀ: -18°C. | none | ଜରୁରୀ ମାଇନସ୍ ଅଠର ଡିଗ୍ରୀ ସେଲସିୟସ୍ | [214715-api-66.wav](../../out/findings/F22/clips/214715-api-66.wav) |
| N-23 | en-IN | Equation: E = mc². | none | Equation E equals M C | [214715-api-133.wav](../../out/findings/F22/clips/214715-api-133.wav) |
| N-23 | en-IN | Equation: H₂SO₄. | none | Equation H S O | [214715-api-134.wav](../../out/findings/F22/clips/214715-api-134.wav) |
| N-23 | en-IN | Equation: 9.8 m/s². | none | Equation nine point eight meter per second squared | [214715-api-135.wav](../../out/findings/F22/clips/214715-api-135.wav) |
| N-23 | en-IN | Equation: 6.02 × 10²³. | none | Equation six point zero two times ten | [214715-api-136.wav](../../out/findings/F22/clips/214715-api-136.wav) |
| N-23 | en-IN | Equation: 3/4 + 1/4 = 1. | none | Equation three by four plus one by four equals one. | [214715-api-137.wav](../../out/findings/F22/clips/214715-api-137.wav) |
| N-23 | en-IN | Equation: \|−5\| = 5. | none | Equation five equals five | [214715-api-138.wav](../../out/findings/F22/clips/214715-api-138.wav) |
| N-24 | hi-IN | समीकरण: E = mc². | none | समीकरण ई इक्वल्स एम सी। | [214715-api-145.wav](../../out/findings/F22/clips/214715-api-145.wav) |
| N-24 | hi-IN | समीकरण: H₂SO₄. | none | समीकरण एच एस ओ | [214715-api-146.wav](../../out/findings/F22/clips/214715-api-146.wav) |
| N-24 | hi-IN | समीकरण: 9.8 m/s². | none | समीकरण नौ दशमलव आठ मीटर पर सेकंड स्क्वेयर्ड। | [214715-api-147.wav](../../out/findings/F22/clips/214715-api-147.wav) |
| N-24 | hi-IN | समीकरण: 6.02 × 10²³. | none | समीकरण छः पॉइंट शून्य दो टाइम्स टेन | [214715-api-148.wav](../../out/findings/F22/clips/214715-api-148.wav) |
| N-24 | hi-IN | समीकरण: 3/4 + 1/4 = 1. | none | समीकरण तीन बाय चार प्लस एक बाय चार इक्वल्स एक। | [214715-api-149.wav](../../out/findings/F22/clips/214715-api-149.wav) |
| N-24 | hi-IN | समीकरण: \|−5\| = 5. | none | समीकरण पाँच इक्वल्स पाँच। | [214715-api-150.wav](../../out/findings/F22/clips/214715-api-150.wav) |
| N-25 | bn-IN | সমীকরণ: E = mc². | none | সমীকরণ ই ইকুয়ালস এন সি | [214715-api-151.wav](../../out/findings/F22/clips/214715-api-151.wav) |
| N-25 | bn-IN | সমীকরণ: H₂SO₄. | none | সমীকরণ এইচ এস ও | [214715-api-152.wav](../../out/findings/F22/clips/214715-api-152.wav) |
| N-25 | bn-IN | সমীকরণ: 9.8 m/s². | none | সমীকরণ নয় দশমিক আট মিটার পার সেকেন্ড স্কোয়ার। | [214715-api-153.wav](../../out/findings/F22/clips/214715-api-153.wav) |
| N-25 | bn-IN | সমীকরণ: 6.02 × 10²³. | none | সমীকরণ ছয় পয়েন্ট শূন্য দুই টাইমস টেন পয়েন্ট | [214715-api-154.wav](../../out/findings/F22/clips/214715-api-154.wav) |
| N-25 | bn-IN | সমীকরণ: 3/4 + 1/4 = 1. | none | সমীকরণ তিন বাই চার প্লাস এক বাই চার ইকুয়ালস এক | [214715-api-155.wav](../../out/findings/F22/clips/214715-api-155.wav) |
| N-25 | bn-IN | সমীকরণ: \|−5\| = 5. | none | সমীকরণ পাঁচ ইকুয়ালস পাঁচ | [214715-api-156.wav](../../out/findings/F22/clips/214715-api-156.wav) |
| N-26 | ta-IN | சமன்பாடு: E = mc². | none | சமன்பாடு ஈ ஈக்வல்ஸ் எம் சி | [214715-api-157.wav](../../out/findings/F22/clips/214715-api-157.wav) |
| N-26 | ta-IN | சமன்பாடு: H₂SO₄. | none | சமன்பாடு எச்எஸ்ஓ. | [214715-api-158.wav](../../out/findings/F22/clips/214715-api-158.wav) |
| N-26 | ta-IN | சமன்பாடு: 9.8 m/s². | none | சமன்பாடு ஒன்பது புள்ளி எட்டு மீட்டர் பர் செகண்ட் ஸ்கொயர்டு | [214715-api-159.wav](../../out/findings/F22/clips/214715-api-159.wav) |
| N-26 | ta-IN | சமன்பாடு: 6.02 × 10²³. | none | சமன்பாடு ஆறு பாயிண்ட் பூஜ்ஜியம் இரண்டு டைம்ஸ் டெக் | [214715-api-160.wav](../../out/findings/F22/clips/214715-api-160.wav) |
| N-26 | ta-IN | சமன்பாடு: 3/4 + 1/4 = 1. | none | சமன்பாடு மூன்று பை நான்கு பிளஸ் ஒன்று பை நான்கு ஈக்குவல்ஸ் ஒன்று | [214715-api-161.wav](../../out/findings/F22/clips/214715-api-161.wav) |
| N-26 | ta-IN | சமன்பாடு: \|−5\| = 5. | none | சமன்பாடு ஐந்து ஈக்குவல்ஸ் ஐந்து | [214715-api-162.wav](../../out/findings/F22/clips/214715-api-162.wav) |
| N-27 | te-IN | సమీకరణం: E = mc². | none | సమీకరణం ఈ ఈక్వల్స్ ఎం సి | [214715-api-169.wav](../../out/findings/F22/clips/214715-api-169.wav) |
| N-27 | te-IN | సమీకరణం: H₂SO₄. | none | సమీకరణం హెచ్ ఎస్ ఓ | [214715-api-170.wav](../../out/findings/F22/clips/214715-api-170.wav) |
| N-27 | te-IN | సమీకరణం: 9.8 m/s². | none | సమీకరణం తొమ్మిది దశాంశం ఎనిమిది మీటర్ పర్ సెకండ్ స్క్వేర్డ్ | [214715-api-171.wav](../../out/findings/F22/clips/214715-api-171.wav) |
| N-27 | te-IN | సమీకరణం: 6.02 × 10²³. | none | సమీకరణం ఆరు పాయింట్ సున్నా రెండు టైమ్స్ | [214715-api-172.wav](../../out/findings/F22/clips/214715-api-172.wav) |
| N-27 | te-IN | సమీకరణం: 3/4 + 1/4 = 1. | none | సమీకరణం మూడు బై నాలుగు ప్లస్ ఒకటి బై నాలుగు ఈక్వల్స్ ఒకటి | [214715-api-173.wav](../../out/findings/F22/clips/214715-api-173.wav) |
| N-27 | te-IN | సమీకరణం: \|−5\| = 5. | none | సమీకరణం ఐదు ఈక్వల్స్ ఐదు | [214715-api-174.wav](../../out/findings/F22/clips/214715-api-174.wav) |
| N-28 | gu-IN | સમીકરણ: E = mc². | none | સમીકરણ ઈ ઇક્વલ્સ એમ સી | [214715-api-175.wav](../../out/findings/F22/clips/214715-api-175.wav) |
| N-28 | gu-IN | સમીકરણ: H₂SO₄. | none | સમીકરણ એચ એસ ઓ | [214715-api-176.wav](../../out/findings/F22/clips/214715-api-176.wav) |
| N-28 | gu-IN | સમીકરણ: 9.8 m/s². | none | સમીકરણ નવ દશાંશ આઠ મીટર પર સેકન્ડ સ્ક્વેડ | [214715-api-177.wav](../../out/findings/F22/clips/214715-api-177.wav) |
| N-28 | gu-IN | સમીકરણ: 6.02 × 10²³. | none | સમીકરણ છ પોઇન્ટ શૂન્ય બે ટાઇમ્સ ડ | [214715-api-178.wav](../../out/findings/F22/clips/214715-api-178.wav) |
| N-28 | gu-IN | સમીકરણ: 3/4 + 1/4 = 1. | none | સમીકરણ ત્રણ બાય ચાર પ્લસ એક બાય ચાર ઇક્વલ્સ એક | [214715-api-179.wav](../../out/findings/F22/clips/214715-api-179.wav) |
| N-28 | gu-IN | સમીકરણ: \|−5\| = 5. | none | સમીકરણ પાંચ ઇક્વલ્સ પાંચ | [214715-api-180.wav](../../out/findings/F22/clips/214715-api-180.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: E = mc². | none | ಸಮೀಕರಣ ಇ ಈಕ್ವಲ್ಸ್ ಎಂ ಸಿ | [214715-api-181.wav](../../out/findings/F22/clips/214715-api-181.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: H₂SO₄. | none | ಸಮೀಕರಣಾ ಎಚ್ ಎಸ್ ಓ | [214715-api-182.wav](../../out/findings/F22/clips/214715-api-182.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 9.8 m/s². | none | ಸಮೀಕರಣ ಒಂಬತ್ತು ದಶಾಂಶ ಎಂಟು ಮೀಟರ್ ಪರ್ ಸೆಕೆಂಡ್ ಸ್ಕ್ವೇರ್ | [214715-api-183.wav](../../out/findings/F22/clips/214715-api-183.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 6.02 × 10²³. | none | ಸಮೀಕರಣ ಆರು ಪಾಯಿಂಟ್ ಸೊನ್ನೆ ಎರಡು ಟೈಮ್ಸ್ ಟೆನ್ | [214715-api-184.wav](../../out/findings/F22/clips/214715-api-184.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: 3/4 + 1/4 = 1. | none | ಸಮೀಕರಣ ಮೂರು ಬೈ ನಾಲ್ಕು ಪ್ಲಸ್ ಒಂದು ಬೈ ನಾಲ್ಕು ಈಕ್ವಲ್ಸ್ ಒಂದು | [214715-api-185.wav](../../out/findings/F22/clips/214715-api-185.wav) |
| N-29 | kn-IN | ಸಮೀಕರಣ: \|−5\| = 5. | none | ಸಮೀಕರಣ ಐದು ಈಕ್ವಲ್ಸ್ ಐದು | [214715-api-186.wav](../../out/findings/F22/clips/214715-api-186.wav) |
| N-30 | ml-IN | സമവാക്യം: E = mc². | none | സമവാക്യം ഇ ഈക്വൽസ് എം സി | [214715-api-187.wav](../../out/findings/F22/clips/214715-api-187.wav) |
| N-30 | ml-IN | സമവാക്യം: H₂SO₄. | none | സമവാക്യം എച്ച് എസ് ഓ | [214715-api-188.wav](../../out/findings/F22/clips/214715-api-188.wav) |
| N-30 | ml-IN | സമവാക്യം: 9.8 m/s². | none | സമവാക്യം ഒമ്പത് ദശാംശം എട്ട് മീറ്റർ പെർ സെക്കൻഡ് സ്ക്വയർ | [214715-api-189.wav](../../out/findings/F22/clips/214715-api-189.wav) |
| N-30 | ml-IN | സമവാക്യം: 6.02 × 10²³. | none | സമവാക്യം ആറ് പോയിന്റ് പൂജ്യം രണ്ട് ടൈംസ് | [214715-api-190.wav](../../out/findings/F22/clips/214715-api-190.wav) |
| N-30 | ml-IN | സമവാക്യം: 3/4 + 1/4 = 1. | none | സമവാക്യം മൂന്ന് ബൈ നാല് പ്ലസ് ഒന്ന് ബൈ നാല് ഈക്വൽസ് ഒന്ന് | [214715-api-191.wav](../../out/findings/F22/clips/214715-api-191.wav) |
| N-30 | ml-IN | സമവാക്യം: \|−5\| = 5. | none | സമവാക്യം അഞ്ച് ഈക്വൽസ് അഞ്ച് | [214715-api-192.wav](../../out/findings/F22/clips/214715-api-192.wav) |
| N-31 | mr-IN | समीकरण: E = mc². | none | समीकरण ई इक्वल्स एम सी | [214715-api-193.wav](../../out/findings/F22/clips/214715-api-193.wav) |
| N-31 | mr-IN | समीकरण: H₂SO₄. | none | समीकरण एच एस ओ | [214715-api-194.wav](../../out/findings/F22/clips/214715-api-194.wav) |
| N-31 | mr-IN | समीकरण: 9.8 m/s². | none | समीकरण नऊ दशांश आठ मीटर पर सेकंड स्क्वेअर्ड | [214715-api-195.wav](../../out/findings/F22/clips/214715-api-195.wav) |
| N-31 | mr-IN | समीकरण: 6.02 × 10²³. | none | समीकरण सहा पॉईंट शून्य दोन टाइम्स टेन | [214715-api-196.wav](../../out/findings/F22/clips/214715-api-196.wav) |
| N-31 | mr-IN | समीकरण: 3/4 + 1/4 = 1. | none | समीकरण तीन बाय चार प्लस एक बाय चार इक्वल्स एक | [214715-api-197.wav](../../out/findings/F22/clips/214715-api-197.wav) |
| N-31 | mr-IN | समीकरण: \|−5\| = 5. | none | समीकरण पाच इक्वल्स पाच | [214715-api-198.wav](../../out/findings/F22/clips/214715-api-198.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: E = mc². | none | ਸਮੀਕਰਨ ਈ ਇਕੁਅਲਜ਼ ਐਮ ਸੀ | [214715-api-199.wav](../../out/findings/F22/clips/214715-api-199.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: H₂SO₄. | none | ਸਮੀਕਰਨ ਐਚ ਐਸ ਓ | [214715-api-200.wav](../../out/findings/F22/clips/214715-api-200.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 9.8 m/s². | none | ਸਮੀਕਰਨ ਨੌਂ ਦਸ਼ਮਲਵ ਅੱਠ ਮੀਟਰ ਪਰ ਸੈਕਿੰਡ ਸਕੁਐਡ। | [214715-api-201.wav](../../out/findings/F22/clips/214715-api-201.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 6.02 × 10²³. | none | ਸਮੀਕਰਨ ਛੇ ਪੁਆਇੰਟ ਸਿਫ਼ਰ ਦੋ ਟਾਈਮਜ਼ ਟੈਨ | [214715-api-202.wav](../../out/findings/F22/clips/214715-api-202.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: 3/4 + 1/4 = 1. | none | ਸਮੀਕਰਨ ਤਿੰਨ ਬਾਈ ਚਾਰ ਪਲੱਸ ਇੱਕ ਬਾਈ ਚਾਰ ਇਕੁਅਲਸ ਇੱਕ। | [214715-api-203.wav](../../out/findings/F22/clips/214715-api-203.wav) |
| N-32 | pa-IN | ਸਮੀਕਰਨ: \|−5\| = 5. | none | ਸਮੀਕਰਨ ਪੰਜ ਇਕੁਅਲਸ ਪੰਜ। | [214715-api-204.wav](../../out/findings/F22/clips/214715-api-204.wav) |
| N-33 | od-IN | ସମୀକରଣ: E = mc². | none | ସମୀକରଣ ଇ ଇକ୍ୱାଲ୍ସ ଏମ୍ ସି | [214715-api-205.wav](../../out/findings/F22/clips/214715-api-205.wav) |
| N-33 | od-IN | ସମୀକରଣ: H₂SO₄. | none | ସମିକରଣ ଏଚ୍ ଏସ୍ ଓ | [214715-api-206.wav](../../out/findings/F22/clips/214715-api-206.wav) |
| N-33 | od-IN | ସମୀକରଣ: 9.8 m/s². | none | ସମୀକରଣ ନଅ ଦଶମିକ ଆଠ ମିଟର ପର୍ ସେକେଣ୍ଡ ସ୍କୋୟାର୍ଡ | [214715-api-207.wav](../../out/findings/F22/clips/214715-api-207.wav) |
| N-33 | od-IN | ସମୀକରଣ: 6.02 × 10²³. | none | ସମୀକରଣ ଛଅ ପଏଣ୍ଟ ଶୂନ ଦୁଇ ଟାଇମ୍ସ | [214715-api-208.wav](../../out/findings/F22/clips/214715-api-208.wav) |
| N-33 | od-IN | ସମୀକରଣ: 3/4 + 1/4 = 1. | none | ସମୀକରଣ ତିନି ବାଇ ଚାରି ପ୍ଲସ୍ ଏକ ବାଇ ଚାରି ଇକ୍ୱାଲ୍ସ ଏକ | [214715-api-209.wav](../../out/findings/F22/clips/214715-api-209.wav) |
| N-33 | od-IN | ସମୀକରଣ: \|−5\| = 5. | none | ସମୀକରଣ ପାଞ୍ଚ ଇକ୍ୱାଲ୍ସ ପାଞ୍ଚ | [214715-api-210.wav](../../out/findings/F22/clips/214715-api-210.wav) |
| N-1 | en-IN | Equation: x = −7. | none | Equation X equals seven | [220458-api-1.wav](../../out/findings/F22/clips/220458-api-1.wav) |
| N-1 | en-IN | Equation: x = -7. | none | Equation x equals minus seven | [220458-api-2.wav](../../out/findings/F22/clips/220458-api-2.wav) |
| N-1 | en-IN | Emergency: 12–15 men. | none | Emergency twelve fifteen men | [220458-api-3.wav](../../out/findings/F22/clips/220458-api-3.wav) |
| N-1 | en-IN | Emergency: 10-12 people. | none | Emergency one zero one two | [220458-api-4.wav](../../out/findings/F22/clips/220458-api-4.wav) |
| N-1 | en-IN | Equation: H2SO4. | none | Equation H two S O four | [220458-api-5.wav](../../out/findings/F22/clips/220458-api-5.wav) |
| N-1 | en-IN | Equation: x^2 + y^2. | none | Equation x to the power two plus y to the power two. | [220458-api-6.wav](../../out/findings/F22/clips/220458-api-6.wav) |
| N-3 | hi-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात। | [220458-api-9.wav](../../out/findings/F22/clips/220458-api-9.wav) |
| N-3 | hi-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स माइनस सात। | [220458-api-10.wav](../../out/findings/F22/clips/220458-api-10.wav) |
| N-3 | hi-IN | आपातकाल: 12–15 men. | none | आपातकाल बारह पंद्रह मेन। | [220458-api-11.wav](../../out/findings/F22/clips/220458-api-11.wav) |
| N-3 | hi-IN | आपातकाल: 10-12 people. | none | आपातकाल एक शून्य एक दो पीपल | [220458-api-12.wav](../../out/findings/F22/clips/220458-api-12.wav) |
| N-3 | hi-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-13.wav](../../out/findings/F22/clips/220458-api-13.wav) |
| N-3 | hi-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पावर दो प्लस वाई टू द पावर दो। | [220458-api-14.wav](../../out/findings/F22/clips/220458-api-14.wav) |
| N-5 | bn-IN | সমীকরণ: x = −7. | none | সমীকরণ এক্স ইকুয়ালস সাত | [220458-api-19.wav](../../out/findings/F22/clips/220458-api-19.wav) |
| N-5 | bn-IN | সমীকরণ: x = -7. | none | সমীকরণ এক্স ইকুয়ালস মাইনাস সাত | [220458-api-20.wav](../../out/findings/F22/clips/220458-api-20.wav) |
| N-5 | bn-IN | জরুরি: 12–15 men. | none | জরুরি বারো পনেরো মেন | [220458-api-21.wav](../../out/findings/F22/clips/220458-api-21.wav) |
| N-5 | bn-IN | জরুরি: 10-12 people. | none | জরুরি এক শূন্য এক দুই পিপল | [220458-api-22.wav](../../out/findings/F22/clips/220458-api-22.wav) |
| N-5 | bn-IN | সমীকরণ: H2SO4. | none | সমীকরণ এইচ টু এস ও ফোর | [220458-api-23.wav](../../out/findings/F22/clips/220458-api-23.wav) |
| N-5 | bn-IN | সমীকরণ: x^2 + y^2. | none | সমীকরণ এক্স টু দ্য পাওয়ার দুই প্লাস ওয়াই টু দ্য পাওয়ার দুই। | [220458-api-24.wav](../../out/findings/F22/clips/220458-api-24.wav) |
| N-7 | ta-IN | சமன்பாடு: x = −7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஏழு | [220458-api-27.wav](../../out/findings/F22/clips/220458-api-27.wav) |
| N-7 | ta-IN | சமன்பாடு: x = -7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் மைனஸ் ஏழு | [220458-api-28.wav](../../out/findings/F22/clips/220458-api-28.wav) |
| N-7 | ta-IN | அவசரம்: 12–15 men. | none | அவசரம் பன்னிரண்டு பதினைந்து மென் | [220458-api-29.wav](../../out/findings/F22/clips/220458-api-29.wav) |
| N-7 | ta-IN | அவசரம்: 10-12 people. | none | அவசரம் ஒன்று பூஜ்ஜியம் ஒன்று இரண்டு பீப்புள் | [220458-api-30.wav](../../out/findings/F22/clips/220458-api-30.wav) |
| N-7 | ta-IN | சமன்பாடு: H2SO4. | none | சமன்பாடு எச் டூ எஸ் ஓ ஃபோர் | [220458-api-31.wav](../../out/findings/F22/clips/220458-api-31.wav) |
| N-7 | ta-IN | சமன்பாடு: x^2 + y^2. | none | சமன்பாடு எக்ஸ் டு த பவர் இரண்டு ப்ளஸ் ஒய் டு த பவர் இரண்டு | [220458-api-32.wav](../../out/findings/F22/clips/220458-api-32.wav) |
| N-9 | te-IN | సమీకరణం: x = −7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఏడు | [220458-api-35.wav](../../out/findings/F22/clips/220458-api-35.wav) |
| N-9 | te-IN | సమీకరణం: x = -7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ మైనస్ ఏడు | [220458-api-36.wav](../../out/findings/F22/clips/220458-api-36.wav) |
| N-9 | te-IN | అత్యవసరం: 12–15 men. | none | అత్యవసరం పన్నెండు పదిహేను మెన్ | [220458-api-37.wav](../../out/findings/F22/clips/220458-api-37.wav) |
| N-9 | te-IN | అత్యవసరం: 10-12 people. | none | అత్యవసరం ఒకటి సున్నా ఒకటి రెండు పీపుల్ | [220458-api-38.wav](../../out/findings/F22/clips/220458-api-38.wav) |
| N-9 | te-IN | సమీకరణం: H2SO4. | none | సమీకరణం హెచ్ టూ ఎస్ ఓ ఫోర్ | [220458-api-39.wav](../../out/findings/F22/clips/220458-api-39.wav) |
| N-9 | te-IN | సమీకరణం: x^2 + y^2. | none | సమీకరణం ఎక్స్ టు ద పవర్ రెండు ప్లస్ వై టు ద పవర్ రెండు | [220458-api-40.wav](../../out/findings/F22/clips/220458-api-40.wav) |
| N-11 | gu-IN | સમીકરણ: x = −7. | none | સમીકરણ એક્સ ઇક્વલ્સ સાત | [220458-api-43.wav](../../out/findings/F22/clips/220458-api-43.wav) |
| N-11 | gu-IN | સમીકરણ: x = -7. | none | સમીકરણ એક્સ ઇક્વલ્સ માઇનસ સાત | [220458-api-44.wav](../../out/findings/F22/clips/220458-api-44.wav) |
| N-11 | gu-IN | કટોકટી: 12–15 men. | none | કટોકટી બાર પંદર મેન | [220458-api-45.wav](../../out/findings/F22/clips/220458-api-45.wav) |
| N-11 | gu-IN | કટોકટી: 10-12 people. | none | કટોકટી એક શૂન્ય એક બે પીપલ | [220458-api-46.wav](../../out/findings/F22/clips/220458-api-46.wav) |
| N-11 | gu-IN | સમીકરણ: H2SO4. | none | સમીકરણ એચ ટુ એસ ઓ ફોર | [220458-api-47.wav](../../out/findings/F22/clips/220458-api-47.wav) |
| N-11 | gu-IN | સમીકરણ: x^2 + y^2. | none | સમીકરણ એક્સ ટુ ધ પાવર બે પ્લસ વાય ટુ ધ પાવર બે | [220458-api-48.wav](../../out/findings/F22/clips/220458-api-48.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = −7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಏಳು | [220458-api-51.wav](../../out/findings/F22/clips/220458-api-51.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = -7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಮೈನಸ್ ಏಳು | [220458-api-52.wav](../../out/findings/F22/clips/220458-api-52.wav) |
| N-13 | kn-IN | ತುರ್ತು: 12–15 men. | none | ತುರ್ತು ಹನ್ನೆರಡು ಹದಿನೈದು ಮೆನ್ | [220458-api-53.wav](../../out/findings/F22/clips/220458-api-53.wav) |
| N-13 | kn-IN | ತುರ್ತು: 10-12 people. | none | ತುರ್ತು ಒಂದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಪೀಪಲ್ | [220458-api-54.wav](../../out/findings/F22/clips/220458-api-54.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: H2SO4. | none | ಸಮೀಕರಣ ಎಚ್ ಟು ಎಸ್ ಓ ಫೋರ್ | [220458-api-55.wav](../../out/findings/F22/clips/220458-api-55.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x^2 + y^2. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಟು ದಿ ಪವರ್ ಎರಡು ಪ್ಲಸ್ ವೈ ಟು ದಿ ಪವರ್ ಎರಡು | [220458-api-56.wav](../../out/findings/F22/clips/220458-api-56.wav) |
| N-15 | ml-IN | സമവാക്യം: x = −7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് ഏഴ് | [220458-api-59.wav](../../out/findings/F22/clips/220458-api-59.wav) |
| N-15 | ml-IN | സമവാക്യം: x = -7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് മൈനസ് ഏഴ് | [220458-api-60.wav](../../out/findings/F22/clips/220458-api-60.wav) |
| N-15 | ml-IN | അടിയന്തരം: 12–15 men. | none | അടിയന്തരം പന്ത്രണ്ട് പതിനഞ്ച് മെൻ | [220458-api-61.wav](../../out/findings/F22/clips/220458-api-61.wav) |
| N-15 | ml-IN | അടിയന്തരം: 10-12 people. | none | അടിയന്തരം ഒന്ന് പൂജ്യം ഒന്ന് രണ്ട് പീപ്പിൾ | [220458-api-62.wav](../../out/findings/F22/clips/220458-api-62.wav) |
| N-15 | ml-IN | സമവാക്യം: H2SO4. | none | സമവാക്യം എച്ച് ടു എസ് ഓ ഫോർ | [220458-api-63.wav](../../out/findings/F22/clips/220458-api-63.wav) |
| N-15 | ml-IN | സമവാക്യം: x^2 + y^2. | none | സമവാക്യം എക്സ് ടു ദ പവർ രണ്ട് പ്ലസ് വൈ ടു ദ പവർ രണ്ട് | [220458-api-64.wav](../../out/findings/F22/clips/220458-api-64.wav) |
| N-17 | mr-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात | [220458-api-67.wav](../../out/findings/F22/clips/220458-api-67.wav) |
| N-17 | mr-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स मायनस सात | [220458-api-68.wav](../../out/findings/F22/clips/220458-api-68.wav) |
| N-17 | mr-IN | आणीबाणी: 12–15 men. | none | आणीबाणी बारा पंधरा मेन | [220458-api-69.wav](../../out/findings/F22/clips/220458-api-69.wav) |
| N-17 | mr-IN | आणीबाणी: 10-12 people. | none | आणीबाणी एक शून्य एक दोन पीपल | [220458-api-70.wav](../../out/findings/F22/clips/220458-api-70.wav) |
| N-17 | mr-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-71.wav](../../out/findings/F22/clips/220458-api-71.wav) |
| N-17 | mr-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पॉवर दोन प्लस वाय टू द पॉवर दोन | [220458-api-72.wav](../../out/findings/F22/clips/220458-api-72.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = −7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਸੱਤ। | [220458-api-75.wav](../../out/findings/F22/clips/220458-api-75.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = -7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਜ਼ ਮਾਈਨਸ ਸੱਤ। | [220458-api-76.wav](../../out/findings/F22/clips/220458-api-76.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 12–15 men. | none | ਐਮਰਜੈਂਸੀ ਬਾਰਾਂ ਪੰਦਰਾਂ ਮਈ। | [220458-api-77.wav](../../out/findings/F22/clips/220458-api-77.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 10-12 people. | none | ਐਮਰਜੈਂਸੀ ਇੱਕ ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਪੀਪਲ। | [220458-api-78.wav](../../out/findings/F22/clips/220458-api-78.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: H2SO4. | none | ਸਮੀਕਰਨ ਐਚ ਟੂ ਐਸ ਓ ਫੋਰ | [220458-api-79.wav](../../out/findings/F22/clips/220458-api-79.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x^2 + y^2. | none | ਸਮੀਕਰਨ ਐਕਸ ਟੂ ਦਾ ਪਾਵਰ ਦੋ ਪਲੱਸ ਵਾਈ ਟੂ ਦਾ ਪਾਵਰ ਦੋ। | [220458-api-80.wav](../../out/findings/F22/clips/220458-api-80.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = −7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ସାତ। | [220458-api-85.wav](../../out/findings/F22/clips/220458-api-85.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = -7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ମାଇନସ୍ ସାତ। | [220458-api-86.wav](../../out/findings/F22/clips/220458-api-86.wav) |
| N-21 | od-IN | ଜରୁରୀ: 12–15 men. | none | ଜରୁରୀ ବାର ପନ୍ଦର ମେନ୍ | [220458-api-87.wav](../../out/findings/F22/clips/220458-api-87.wav) |
| N-21 | od-IN | ଜରୁରୀ: 10-12 people. | none | ଜରୁରୀ ଏକ ଶୂନ ଏକ ଦୁଇ ପିପଲ୍ | [220458-api-88.wav](../../out/findings/F22/clips/220458-api-88.wav) |
| N-21 | od-IN | ସମୀକରଣ: H2SO4. | none | ସମୀକରଣ ଏଚ୍ ଟୁ ଏସ୍ ଓ ଫୋର୍ | [220458-api-89.wav](../../out/findings/F22/clips/220458-api-89.wav) |
| N-21 | od-IN | ସମୀକରଣ: x^2 + y^2. | none | ସମୀକରଣ ଏକ୍ସ ଟୁ ଦ ପାୱାର୍ ଦୁଇ ପ୍ଲସ୍ ୱାଇ ଟୁ ଦ ପାୱାର୍ ଦୁଇ | [220458-api-90.wav](../../out/findings/F22/clips/220458-api-90.wav) |

## F23. A number range is read as one string of digits

**Severity: Critical.** '12-15 men' is said as 'one two one five men' (heard as 1215) and '10-12 people' as 'one zero one two'. All 11 languages. With an en dash it says 'twelve fifteen', still no 'to'.

Source runs: `skill-1798474635664-1` (2026-12-28-214715-api-live), `skill-1798475698301-1` (2026-12-28-220458-api-live). Every request and reply: [F23/evidence.json](F23/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Emergency: FIR No. 0045/2026. | none | Emergency F I R No zero zero four five by twenty twenty six | [214715-api-67.wav](../../out/findings/F23/clips/214715-api-67.wav) |
| N-12 | en-IN | Emergency: Section 302. | none | Emergency Section three hundred and two | [214715-api-68.wav](../../out/findings/F23/clips/214715-api-68.wav) |
| N-12 | en-IN | Emergency: MH 12 DE 0001. | none | Emergency M H one two D E zero zero zero one | [214715-api-69.wav](../../out/findings/F23/clips/214715-api-69.wav) |
| N-12 | en-IN | Emergency: 9 mm pistol. | none | Emergency nine millimeter pistol | [214715-api-70.wav](../../out/findings/F23/clips/214715-api-70.wav) |
| N-12 | en-IN | Emergency: 12-15 men. | none | Emergency one two one five men | [214715-api-71.wav](../../out/findings/F23/clips/214715-api-71.wav) |
| N-12 | en-IN | Emergency: Helpline 1930. | none | Emergency Helpline one nine three zero | [214715-api-72.wav](../../out/findings/F23/clips/214715-api-72.wav) |
| N-13 | hi-IN | आपातकाल: FIR No. 0045/2026. | none | आपातकाल एफ आई आर एन ओ शून्य शून्य चार पाँच बाई दो हज़ार छब्बीस | [214715-api-73.wav](../../out/findings/F23/clips/214715-api-73.wav) |
| N-13 | hi-IN | आपातकाल: Section 302. | none | आपातकाल सेक्शन तीन सौ दो। | [214715-api-74.wav](../../out/findings/F23/clips/214715-api-74.wav) |
| N-13 | hi-IN | आपातकाल: MH 12 DE 0001. | none | आपातकाल एम एच एक दो डी ई शून्य शून्य शून्य एक। | [214715-api-75.wav](../../out/findings/F23/clips/214715-api-75.wav) |
| N-13 | hi-IN | आपातकाल: 9 mm pistol. | none | आपातकाल नौ मिलीमीटर पिस्टल। | [214715-api-76.wav](../../out/findings/F23/clips/214715-api-76.wav) |
| N-13 | hi-IN | आपातकाल: 12-15 men. | none | आपातकाल एक दो एक पाँच मैन। | [214715-api-77.wav](../../out/findings/F23/clips/214715-api-77.wav) |
| N-13 | hi-IN | आपातकाल: Helpline 1930. | none | आपातकाल हेल्पलाइन एक नौ तीन शून्य | [214715-api-78.wav](../../out/findings/F23/clips/214715-api-78.wav) |
| N-14 | bn-IN | জরুরি: FIR No. 0045/2026. | none | জরুরি এফ আই আর নো শূন্য শূন্য চার পাঁচ বাই দুই হাজার ছাব্বিশ | [214715-api-79.wav](../../out/findings/F23/clips/214715-api-79.wav) |
| N-14 | bn-IN | জরুরি: Section 302. | none | জরুরি সেকশন তিনশো দুই। | [214715-api-80.wav](../../out/findings/F23/clips/214715-api-80.wav) |
| N-14 | bn-IN | জরুরি: MH 12 DE 0001. | none | জরুরি এম এইচ এক দুই ডি ই শূন্য শূন্য শূন্য এক | [214715-api-81.wav](../../out/findings/F23/clips/214715-api-81.wav) |
| N-14 | bn-IN | জরুরি: 9 mm pistol. | none | জরুরি নয় মিলিমিটার পিস্তল | [214715-api-82.wav](../../out/findings/F23/clips/214715-api-82.wav) |
| N-14 | bn-IN | জরুরি: 12-15 men. | none | জরুরি এক দুই এক পাঁচ মেন | [214715-api-83.wav](../../out/findings/F23/clips/214715-api-83.wav) |
| N-14 | bn-IN | জরুরি: Helpline 1930. | none | জরুরি হেল্পলাইন এক নয় তিন শূন্য | [214715-api-84.wav](../../out/findings/F23/clips/214715-api-84.wav) |
| N-15 | ta-IN | அவசரம்: FIR No. 0045/2026. | none | அவசரம் ஃபைவ் ஆர் நைன் பூஜ்ஜியம் பூஜ்ஜியம் நான்கு ஐந்து பை இரண்டாயிரத்து இருபத்து ஆறு | [214715-api-85.wav](../../out/findings/F23/clips/214715-api-85.wav) |
| N-15 | ta-IN | அவசரம்: Section 302. | none | அவசரம் செக்ஷன் முந்நூற்று இரண்டு | [214715-api-86.wav](../../out/findings/F23/clips/214715-api-86.wav) |
| N-15 | ta-IN | அவசரம்: MH 12 DE 0001. | none | அவசரம் எம்எச் ஒன்று இரண்டு டிஇ பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் ஒன்று | [214715-api-87.wav](../../out/findings/F23/clips/214715-api-87.wav) |
| N-15 | ta-IN | அவசரம்: 9 mm pistol. | none | அவசரம் ஒன்பது மில்லிமீட்டர் பிஸ்டல் | [214715-api-88.wav](../../out/findings/F23/clips/214715-api-88.wav) |
| N-15 | ta-IN | அவசரம்: 12-15 men. | none | அவசரம் ஒன்று இரண்டு ஒன்று ஐந்து மென் | [214715-api-89.wav](../../out/findings/F23/clips/214715-api-89.wav) |
| N-15 | ta-IN | அவசரம்: Helpline 1930. | none | அவசரம் ஹெல்ப்லைன் ஒன்று ஒன்பது மூன்று பூஜ்ஜியம் | [214715-api-90.wav](../../out/findings/F23/clips/214715-api-90.wav) |
| N-16 | te-IN | అత్యవసరం: FIR No. 0045/2026. | none | అత్యవసరం ఎఫ్ఐఆర్ న సున్నా సున్నా నాలుగు ఐదు బై రెండువేల ఇరవై ఆరు | [214715-api-91.wav](../../out/findings/F23/clips/214715-api-91.wav) |
| N-16 | te-IN | అత్యవసరం: Section 302. | none | అత్యవసరం సెక్షన్ మూడు వందల రెండు | [214715-api-92.wav](../../out/findings/F23/clips/214715-api-92.wav) |
| N-16 | te-IN | అత్యవసరం: MH 12 DE 0001. | none | అత్యవసరం ఎంహెచ్ ఒకటి రెండు డి ఈ సున్నా సున్నా సున్నా ఒకటి | [214715-api-93.wav](../../out/findings/F23/clips/214715-api-93.wav) |
| N-16 | te-IN | అత్యవసరం: 9 mm pistol. | none | అత్యవసరం తొమ్మిది మిల్లీమీటర్ పిస్టల్ | [214715-api-94.wav](../../out/findings/F23/clips/214715-api-94.wav) |
| N-16 | te-IN | అత్యవసరం: 12-15 men. | none | అత్యవసరం ఒకటి రెండు ఒకటి ఐదు మెన్ | [214715-api-95.wav](../../out/findings/F23/clips/214715-api-95.wav) |
| N-16 | te-IN | అత్యవసరం: Helpline 1930. | none | అత్యవసరం హెల్ప్‌లైన్ ఒకటి తొమ్మిది మూడు సున్నా | [214715-api-96.wav](../../out/findings/F23/clips/214715-api-96.wav) |
| N-17 | gu-IN | કટોકટી: FIR No. 0045/2026. | none | કટોકટી એફ આઈ આર નંબર શૂન્ય શૂન્ય ચાર પાંચ બાય બે હજાર છવ્વીસ | [214715-api-97.wav](../../out/findings/F23/clips/214715-api-97.wav) |
| N-17 | gu-IN | કટોકટી: Section 302. | none | કટોકટી સેક્શન ત્રણસો બે | [214715-api-98.wav](../../out/findings/F23/clips/214715-api-98.wav) |
| N-17 | gu-IN | કટોકટી: MH 12 DE 0001. | none | કટોકટી એમ એચ એક બે ડી ઈ શૂન્ય શૂન્ય શૂન્ય એક | [214715-api-99.wav](../../out/findings/F23/clips/214715-api-99.wav) |
| N-17 | gu-IN | કટોકટી: 9 mm pistol. | none | કટોકટી નવ મિલીમીટર પિસ્ટલ | [214715-api-100.wav](../../out/findings/F23/clips/214715-api-100.wav) |
| N-17 | gu-IN | કટોકટી: 12-15 men. | none | કટોકટી એક બે એક પાંચ મેન | [214715-api-101.wav](../../out/findings/F23/clips/214715-api-101.wav) |
| N-17 | gu-IN | કટોકટી: Helpline 1930. | none | કટોકટી હેલ્પલાઇન એક નવ ત્રણ શૂન્ય | [214715-api-102.wav](../../out/findings/F23/clips/214715-api-102.wav) |
| N-18 | kn-IN | ತುರ್ತು: FIR No. 0045/2026. | none | ತುರ್ತು ಎಫ್ ಐ ಆರ್ ನಂಬರ್ ಸೊನ್ನೆ ಸೊನ್ನೆ ನಾಲ್ಕು ಐದು ಬೈ ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತಾರು | [214715-api-103.wav](../../out/findings/F23/clips/214715-api-103.wav) |
| N-18 | kn-IN | ತುರ್ತು: Section 302. | none | ತುರ್ತು ಸೆಕ್ಷನ್ ಮುನ್ನೂರೆರಡು | [214715-api-104.wav](../../out/findings/F23/clips/214715-api-104.wav) |
| N-18 | kn-IN | ತುರ್ತು: MH 12 DE 0001. | none | ತುರ್ತು ಎಂ ಎಚ್ ಒಂದು ಎರಡು ಡಿ ಇ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಒಂದು | [214715-api-105.wav](../../out/findings/F23/clips/214715-api-105.wav) |
| N-18 | kn-IN | ತುರ್ತು: 9 mm pistol. | none | ತುರ್ತು ಒಂಬತ್ತು ಮಿಲಿಮೀಟರ್ ಪಿಸ್ಟಲ್ | [214715-api-106.wav](../../out/findings/F23/clips/214715-api-106.wav) |
| N-18 | kn-IN | ತುರ್ತು: 12-15 men. | none | ತುರ್ತು ಒಂದು ಎರಡು ಒಂದು ಐದು | [214715-api-107.wav](../../out/findings/F23/clips/214715-api-107.wav) |
| N-18 | kn-IN | ತುರ್ತು: Helpline 1930. | none | ತುರ್ತು ಹೆಲ್ಪ್ಲೈನ್ ಒಂದು ಒಂಬತ್ತು ಮೂರು ಸೊನ್ನೆ | [214715-api-108.wav](../../out/findings/F23/clips/214715-api-108.wav) |
| N-19 | ml-IN | അടിയന്തരം: FIR No. 0045/2026. | none | അടിയന്തരം എഫ് ഐ ആർ എൻ ഒ ബോബില ദ ദി അഞ്ച് ആൻഡ് എയ്റ്റ് ആർ ദ ഡേറ്റ് ഇരുപത്തി ആറ് | [214715-api-109.wav](../../out/findings/F23/clips/214715-api-109.wav) |
| N-19 | ml-IN | അടിയന്തരം: Section 302. | none | അടിയന്തരം സെക്ഷൻ മുന്നൂറ്റി രണ്ട് | [214715-api-110.wav](../../out/findings/F23/clips/214715-api-110.wav) |
| N-19 | ml-IN | അടിയന്തരം: MH 12 DE 0001. | none | അടിയന്തരം എം എച്ച് ഒന്ന് രണ്ട് ഡി ഇ പൂജ്യം പൂജ്യം പൂജ്യം ഒന്ന് | [214715-api-111.wav](../../out/findings/F23/clips/214715-api-111.wav) |
| N-19 | ml-IN | അടിയന്തരം: 9 mm pistol. | none | അടിയന്തരം ഒമ്പത് മില്ലിമീറ്റർ പിസ്റ്റൾ | [214715-api-112.wav](../../out/findings/F23/clips/214715-api-112.wav) |
| N-19 | ml-IN | അടിയന്തരം: 12-15 men. | none | അടിയന്തരം ഒന്ന് രണ്ട് ഒന്ന് അഞ്ച് മെൻ | [214715-api-113.wav](../../out/findings/F23/clips/214715-api-113.wav) |
| N-19 | ml-IN | അടിയന്തരം: Helpline 1930. | none | അടിയന്തരം ഹെൽപ്പ് ലൈൻ ഒന്ന് ഒമ്പത് മൂന്ന് പൂജ്യം | [214715-api-114.wav](../../out/findings/F23/clips/214715-api-114.wav) |
| N-20 | mr-IN | आणीबाणी: FIR No. 0045/2026. | none | आणीबाणी फियरारनोम शून्य शून्य चार पाच बाय दोन हजार सव्वीस | [214715-api-115.wav](../../out/findings/F23/clips/214715-api-115.wav) |
| N-20 | mr-IN | आणीबाणी: Section 302. | none | आणीबाणी सेक्शन तीनशे दोन | [214715-api-116.wav](../../out/findings/F23/clips/214715-api-116.wav) |
| N-20 | mr-IN | आणीबाणी: MH 12 DE 0001. | none | आणीबाणी एम एच एक दोन डी ई शून्य शून्य शून्य एक | [214715-api-117.wav](../../out/findings/F23/clips/214715-api-117.wav) |
| N-20 | mr-IN | आणीबाणी: 9 mm pistol. | none | आणीबाणी नऊ मिलिमीटर पिस्टोल | [214715-api-118.wav](../../out/findings/F23/clips/214715-api-118.wav) |
| N-20 | mr-IN | आणीबाणी: 12-15 men. | none | आणीबाणी एक दोन एक पाच मेन | [214715-api-119.wav](../../out/findings/F23/clips/214715-api-119.wav) |
| N-20 | mr-IN | आणीबाणी: Helpline 1930. | none | आणीबाणी हेल्पलाईन एक नऊ तीन शून्य | [214715-api-120.wav](../../out/findings/F23/clips/214715-api-120.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: FIR No. 0045/2026. | none | ਐਮਰਜੈਂਸੀ ਐਫ ਆਈ ਆਰ ਨੌਂ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਚਾਰ ਪੰਜ ਬਾਏ ਦੋ ਹਜ਼ਾਰ ਛੱਬੀ। | [214715-api-121.wav](../../out/findings/F23/clips/214715-api-121.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: Section 302. | none | ਐਮਰਜੈਂਸੀ ਸੈਕਸ਼ਨ ਤਿੰਨ ਸੌ ਦੋ। | [214715-api-122.wav](../../out/findings/F23/clips/214715-api-122.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: MH 12 DE 0001. | none | ਐਮਰਜੈਂਸੀ ਐਮ ਐਚ ਇੱਕ ਦੋ ਡੀ ਈ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਇੱਕ। | [214715-api-123.wav](../../out/findings/F23/clips/214715-api-123.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: 9 mm pistol. | none | ਐਮਰਜੈਂਸੀ ਨੌ ਮਿਲੀਮੀਟਰ ਪਿਸਟਲ | [214715-api-124.wav](../../out/findings/F23/clips/214715-api-124.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: 12-15 men. | none | ਐਮਰਜੈਂਸੀ ਇੱਕ ਦੋ ਇੱਕ ਪੰਜ ਮੈਨ। | [214715-api-125.wav](../../out/findings/F23/clips/214715-api-125.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: Helpline 1930. | none | ਐਮਰਜੈਂਸੀ ਹੈਲਪਲਾਈਨ ਇੱਕ ਨੌਂ ਤਿੰਨ ਸਿਫ਼ਰ। | [214715-api-126.wav](../../out/findings/F23/clips/214715-api-126.wav) |
| N-22 | od-IN | ଜରୁରୀ: FIR No. 0045/2026. | none | ଜରୁରୀ ଏଫ୍ ଆଇ ଆର୍ ନମ୍ବର ଶୂନ ଶୂନ ଚାରି ପାଞ୍ଚ ବାଇ ଦୁଇ ହଜାର ଛବିଶ | [214715-api-127.wav](../../out/findings/F23/clips/214715-api-127.wav) |
| N-22 | od-IN | ଜରୁରୀ: Section 302. | none | ଜରୁରୀ ସେକ୍ସନ୍ ତିନିଶହ ଦୁଇ | [214715-api-128.wav](../../out/findings/F23/clips/214715-api-128.wav) |
| N-22 | od-IN | ଜରୁରୀ: MH 12 DE 0001. | none | ଜରୁରୀ ଏମ୍ ଏଚ୍ ଏକ ଦୁଇ ଡି ଇ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଏକ | [214715-api-129.wav](../../out/findings/F23/clips/214715-api-129.wav) |
| N-22 | od-IN | ଜରୁରୀ: 9 mm pistol. | none | ଜରୁରୀ ନଅ ମିଲିମିଟର ପିଷ୍ଟୋଲ | [214715-api-130.wav](../../out/findings/F23/clips/214715-api-130.wav) |
| N-22 | od-IN | ଜରୁରୀ: 12-15 men. | none | ଜରୁରୀ ଏକ ଦୁଇ ଏକ ପାଞ୍ଚ ମେନ୍ | [214715-api-131.wav](../../out/findings/F23/clips/214715-api-131.wav) |
| N-22 | od-IN | ଜରୁରୀ: Helpline 1930. | none | ଜରୁରୀ ହେଲ୍ପଲାଇନ୍ ଏକ ନଅ ତିନି ଶୂନ୍ୟ | [214715-api-132.wav](../../out/findings/F23/clips/214715-api-132.wav) |
| N-1 | en-IN | Equation: x = −7. | none | Equation X equals seven | [220458-api-1.wav](../../out/findings/F23/clips/220458-api-1.wav) |
| N-1 | en-IN | Equation: x = -7. | none | Equation x equals minus seven | [220458-api-2.wav](../../out/findings/F23/clips/220458-api-2.wav) |
| N-1 | en-IN | Emergency: 12–15 men. | none | Emergency twelve fifteen men | [220458-api-3.wav](../../out/findings/F23/clips/220458-api-3.wav) |
| N-1 | en-IN | Emergency: 10-12 people. | none | Emergency one zero one two | [220458-api-4.wav](../../out/findings/F23/clips/220458-api-4.wav) |
| N-1 | en-IN | Equation: H2SO4. | none | Equation H two S O four | [220458-api-5.wav](../../out/findings/F23/clips/220458-api-5.wav) |
| N-1 | en-IN | Equation: x^2 + y^2. | none | Equation x to the power two plus y to the power two. | [220458-api-6.wav](../../out/findings/F23/clips/220458-api-6.wav) |
| N-3 | hi-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात। | [220458-api-9.wav](../../out/findings/F23/clips/220458-api-9.wav) |
| N-3 | hi-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स माइनस सात। | [220458-api-10.wav](../../out/findings/F23/clips/220458-api-10.wav) |
| N-3 | hi-IN | आपातकाल: 12–15 men. | none | आपातकाल बारह पंद्रह मेन। | [220458-api-11.wav](../../out/findings/F23/clips/220458-api-11.wav) |
| N-3 | hi-IN | आपातकाल: 10-12 people. | none | आपातकाल एक शून्य एक दो पीपल | [220458-api-12.wav](../../out/findings/F23/clips/220458-api-12.wav) |
| N-3 | hi-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-13.wav](../../out/findings/F23/clips/220458-api-13.wav) |
| N-3 | hi-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पावर दो प्लस वाई टू द पावर दो। | [220458-api-14.wav](../../out/findings/F23/clips/220458-api-14.wav) |
| N-5 | bn-IN | সমীকরণ: x = −7. | none | সমীকরণ এক্স ইকুয়ালস সাত | [220458-api-19.wav](../../out/findings/F23/clips/220458-api-19.wav) |
| N-5 | bn-IN | সমীকরণ: x = -7. | none | সমীকরণ এক্স ইকুয়ালস মাইনাস সাত | [220458-api-20.wav](../../out/findings/F23/clips/220458-api-20.wav) |
| N-5 | bn-IN | জরুরি: 12–15 men. | none | জরুরি বারো পনেরো মেন | [220458-api-21.wav](../../out/findings/F23/clips/220458-api-21.wav) |
| N-5 | bn-IN | জরুরি: 10-12 people. | none | জরুরি এক শূন্য এক দুই পিপল | [220458-api-22.wav](../../out/findings/F23/clips/220458-api-22.wav) |
| N-5 | bn-IN | সমীকরণ: H2SO4. | none | সমীকরণ এইচ টু এস ও ফোর | [220458-api-23.wav](../../out/findings/F23/clips/220458-api-23.wav) |
| N-5 | bn-IN | সমীকরণ: x^2 + y^2. | none | সমীকরণ এক্স টু দ্য পাওয়ার দুই প্লাস ওয়াই টু দ্য পাওয়ার দুই। | [220458-api-24.wav](../../out/findings/F23/clips/220458-api-24.wav) |
| N-7 | ta-IN | சமன்பாடு: x = −7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் ஏழு | [220458-api-27.wav](../../out/findings/F23/clips/220458-api-27.wav) |
| N-7 | ta-IN | சமன்பாடு: x = -7. | none | சமன்பாடு எக்ஸ் ஈக்குவல்ஸ் மைனஸ் ஏழு | [220458-api-28.wav](../../out/findings/F23/clips/220458-api-28.wav) |
| N-7 | ta-IN | அவசரம்: 12–15 men. | none | அவசரம் பன்னிரண்டு பதினைந்து மென் | [220458-api-29.wav](../../out/findings/F23/clips/220458-api-29.wav) |
| N-7 | ta-IN | அவசரம்: 10-12 people. | none | அவசரம் ஒன்று பூஜ்ஜியம் ஒன்று இரண்டு பீப்புள் | [220458-api-30.wav](../../out/findings/F23/clips/220458-api-30.wav) |
| N-7 | ta-IN | சமன்பாடு: H2SO4. | none | சமன்பாடு எச் டூ எஸ் ஓ ஃபோர் | [220458-api-31.wav](../../out/findings/F23/clips/220458-api-31.wav) |
| N-7 | ta-IN | சமன்பாடு: x^2 + y^2. | none | சமன்பாடு எக்ஸ் டு த பவர் இரண்டு ப்ளஸ் ஒய் டு த பவர் இரண்டு | [220458-api-32.wav](../../out/findings/F23/clips/220458-api-32.wav) |
| N-9 | te-IN | సమీకరణం: x = −7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ ఏడు | [220458-api-35.wav](../../out/findings/F23/clips/220458-api-35.wav) |
| N-9 | te-IN | సమీకరణం: x = -7. | none | సమీకరణం ఎక్స్ ఈక్వల్స్ మైనస్ ఏడు | [220458-api-36.wav](../../out/findings/F23/clips/220458-api-36.wav) |
| N-9 | te-IN | అత్యవసరం: 12–15 men. | none | అత్యవసరం పన్నెండు పదిహేను మెన్ | [220458-api-37.wav](../../out/findings/F23/clips/220458-api-37.wav) |
| N-9 | te-IN | అత్యవసరం: 10-12 people. | none | అత్యవసరం ఒకటి సున్నా ఒకటి రెండు పీపుల్ | [220458-api-38.wav](../../out/findings/F23/clips/220458-api-38.wav) |
| N-9 | te-IN | సమీకరణం: H2SO4. | none | సమీకరణం హెచ్ టూ ఎస్ ఓ ఫోర్ | [220458-api-39.wav](../../out/findings/F23/clips/220458-api-39.wav) |
| N-9 | te-IN | సమీకరణం: x^2 + y^2. | none | సమీకరణం ఎక్స్ టు ద పవర్ రెండు ప్లస్ వై టు ద పవర్ రెండు | [220458-api-40.wav](../../out/findings/F23/clips/220458-api-40.wav) |
| N-11 | gu-IN | સમીકરણ: x = −7. | none | સમીકરણ એક્સ ઇક્વલ્સ સાત | [220458-api-43.wav](../../out/findings/F23/clips/220458-api-43.wav) |
| N-11 | gu-IN | સમીકરણ: x = -7. | none | સમીકરણ એક્સ ઇક્વલ્સ માઇનસ સાત | [220458-api-44.wav](../../out/findings/F23/clips/220458-api-44.wav) |
| N-11 | gu-IN | કટોકટી: 12–15 men. | none | કટોકટી બાર પંદર મેન | [220458-api-45.wav](../../out/findings/F23/clips/220458-api-45.wav) |
| N-11 | gu-IN | કટોકટી: 10-12 people. | none | કટોકટી એક શૂન્ય એક બે પીપલ | [220458-api-46.wav](../../out/findings/F23/clips/220458-api-46.wav) |
| N-11 | gu-IN | સમીકરણ: H2SO4. | none | સમીકરણ એચ ટુ એસ ઓ ફોર | [220458-api-47.wav](../../out/findings/F23/clips/220458-api-47.wav) |
| N-11 | gu-IN | સમીકરણ: x^2 + y^2. | none | સમીકરણ એક્સ ટુ ધ પાવર બે પ્લસ વાય ટુ ધ પાવર બે | [220458-api-48.wav](../../out/findings/F23/clips/220458-api-48.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = −7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಏಳು | [220458-api-51.wav](../../out/findings/F23/clips/220458-api-51.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x = -7. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಈಕ್ವಲ್ಸ್ ಮೈನಸ್ ಏಳು | [220458-api-52.wav](../../out/findings/F23/clips/220458-api-52.wav) |
| N-13 | kn-IN | ತುರ್ತು: 12–15 men. | none | ತುರ್ತು ಹನ್ನೆರಡು ಹದಿನೈದು ಮೆನ್ | [220458-api-53.wav](../../out/findings/F23/clips/220458-api-53.wav) |
| N-13 | kn-IN | ತುರ್ತು: 10-12 people. | none | ತುರ್ತು ಒಂದು ಸೊನ್ನೆ ಒಂದು ಎರಡು ಪೀಪಲ್ | [220458-api-54.wav](../../out/findings/F23/clips/220458-api-54.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: H2SO4. | none | ಸಮೀಕರಣ ಎಚ್ ಟು ಎಸ್ ಓ ಫೋರ್ | [220458-api-55.wav](../../out/findings/F23/clips/220458-api-55.wav) |
| N-13 | kn-IN | ಸಮೀಕರಣ: x^2 + y^2. | none | ಸಮೀಕರಣ ಎಕ್ಸ್ ಟು ದಿ ಪವರ್ ಎರಡು ಪ್ಲಸ್ ವೈ ಟು ದಿ ಪವರ್ ಎರಡು | [220458-api-56.wav](../../out/findings/F23/clips/220458-api-56.wav) |
| N-15 | ml-IN | സമവാക്യം: x = −7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് ഏഴ് | [220458-api-59.wav](../../out/findings/F23/clips/220458-api-59.wav) |
| N-15 | ml-IN | സമവാക്യം: x = -7. | none | സമവാക്യം എക്സ് ഈക്വൽസ് മൈനസ് ഏഴ് | [220458-api-60.wav](../../out/findings/F23/clips/220458-api-60.wav) |
| N-15 | ml-IN | അടിയന്തരം: 12–15 men. | none | അടിയന്തരം പന്ത്രണ്ട് പതിനഞ്ച് മെൻ | [220458-api-61.wav](../../out/findings/F23/clips/220458-api-61.wav) |
| N-15 | ml-IN | അടിയന്തരം: 10-12 people. | none | അടിയന്തരം ഒന്ന് പൂജ്യം ഒന്ന് രണ്ട് പീപ്പിൾ | [220458-api-62.wav](../../out/findings/F23/clips/220458-api-62.wav) |
| N-15 | ml-IN | സമവാക്യം: H2SO4. | none | സമവാക്യം എച്ച് ടു എസ് ഓ ഫോർ | [220458-api-63.wav](../../out/findings/F23/clips/220458-api-63.wav) |
| N-15 | ml-IN | സമവാക്യം: x^2 + y^2. | none | സമവാക്യം എക്സ് ടു ദ പവർ രണ്ട് പ്ലസ് വൈ ടു ദ പവർ രണ്ട് | [220458-api-64.wav](../../out/findings/F23/clips/220458-api-64.wav) |
| N-17 | mr-IN | समीकरण: x = −7. | none | समीकरण एक्स इक्वल्स सात | [220458-api-67.wav](../../out/findings/F23/clips/220458-api-67.wav) |
| N-17 | mr-IN | समीकरण: x = -7. | none | समीकरण एक्स इक्वल्स मायनस सात | [220458-api-68.wav](../../out/findings/F23/clips/220458-api-68.wav) |
| N-17 | mr-IN | आणीबाणी: 12–15 men. | none | आणीबाणी बारा पंधरा मेन | [220458-api-69.wav](../../out/findings/F23/clips/220458-api-69.wav) |
| N-17 | mr-IN | आणीबाणी: 10-12 people. | none | आणीबाणी एक शून्य एक दोन पीपल | [220458-api-70.wav](../../out/findings/F23/clips/220458-api-70.wav) |
| N-17 | mr-IN | समीकरण: H2SO4. | none | समीकरण एच टू एस ओ फोर | [220458-api-71.wav](../../out/findings/F23/clips/220458-api-71.wav) |
| N-17 | mr-IN | समीकरण: x^2 + y^2. | none | समीकरण एक्स टू द पॉवर दोन प्लस वाय टू द पॉवर दोन | [220458-api-72.wav](../../out/findings/F23/clips/220458-api-72.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = −7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਸ ਸੱਤ। | [220458-api-75.wav](../../out/findings/F23/clips/220458-api-75.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x = -7. | none | ਸਮੀਕਰਨ ਐਕਸ ਇਕੁਅਲਜ਼ ਮਾਈਨਸ ਸੱਤ। | [220458-api-76.wav](../../out/findings/F23/clips/220458-api-76.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 12–15 men. | none | ਐਮਰਜੈਂਸੀ ਬਾਰਾਂ ਪੰਦਰਾਂ ਮਈ। | [220458-api-77.wav](../../out/findings/F23/clips/220458-api-77.wav) |
| N-19 | pa-IN | ਐਮਰਜੈਂਸੀ: 10-12 people. | none | ਐਮਰਜੈਂਸੀ ਇੱਕ ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਪੀਪਲ। | [220458-api-78.wav](../../out/findings/F23/clips/220458-api-78.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: H2SO4. | none | ਸਮੀਕਰਨ ਐਚ ਟੂ ਐਸ ਓ ਫੋਰ | [220458-api-79.wav](../../out/findings/F23/clips/220458-api-79.wav) |
| N-19 | pa-IN | ਸਮੀਕਰਨ: x^2 + y^2. | none | ਸਮੀਕਰਨ ਐਕਸ ਟੂ ਦਾ ਪਾਵਰ ਦੋ ਪਲੱਸ ਵਾਈ ਟੂ ਦਾ ਪਾਵਰ ਦੋ। | [220458-api-80.wav](../../out/findings/F23/clips/220458-api-80.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = −7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ସାତ। | [220458-api-85.wav](../../out/findings/F23/clips/220458-api-85.wav) |
| N-21 | od-IN | ସମୀକରଣ: x = -7. | none | ସମୀକରଣ ଏକ୍ସ ଇକ୍ୱାଲ୍ସ ମାଇନସ୍ ସାତ। | [220458-api-86.wav](../../out/findings/F23/clips/220458-api-86.wav) |
| N-21 | od-IN | ଜରୁରୀ: 12–15 men. | none | ଜରୁରୀ ବାର ପନ୍ଦର ମେନ୍ | [220458-api-87.wav](../../out/findings/F23/clips/220458-api-87.wav) |
| N-21 | od-IN | ଜରୁରୀ: 10-12 people. | none | ଜରୁରୀ ଏକ ଶୂନ ଏକ ଦୁଇ ପିପଲ୍ | [220458-api-88.wav](../../out/findings/F23/clips/220458-api-88.wav) |
| N-21 | od-IN | ସମୀକରଣ: H2SO4. | none | ସମୀକରଣ ଏଚ୍ ଟୁ ଏସ୍ ଓ ଫୋର୍ | [220458-api-89.wav](../../out/findings/F23/clips/220458-api-89.wav) |
| N-21 | od-IN | ସମୀକରଣ: x^2 + y^2. | none | ସମୀକରଣ ଏକ୍ସ ଟୁ ଦ ପାୱାର୍ ଦୁଇ ପ୍ଲସ୍ ୱାଇ ଟୁ ଦ ପାୱାର୍ ଦୁଇ | [220458-api-90.wav](../../out/findings/F23/clips/220458-api-90.wav) |

## F24. "No." in a case number can be said as "nine"

**Severity: High.** In 'FIR No. 0045/2026' the word No. is said as 'nine' (hi, pa, od), a bare 'no', or merged into a made-up word (Marathi; Malayalam once). Without 'No.' the number is correct in all 11.

Source runs: `skill-1798474635664-1` (2026-12-28-214715-api-live), `skill-1798475698301-1` (2026-12-28-220458-api-live). Every request and reply: [F24/evidence.json](F24/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Emergency: FIR No. 0045/2026. | none | Emergency F I R No zero zero four five by twenty twenty six | [214715-api-67.wav](../../out/findings/F24/clips/214715-api-67.wav) |
| N-12 | en-IN | Emergency: Section 302. | none | Emergency Section three hundred and two | [214715-api-68.wav](../../out/findings/F24/clips/214715-api-68.wav) |
| N-12 | en-IN | Emergency: MH 12 DE 0001. | none | Emergency M H one two D E zero zero zero one | [214715-api-69.wav](../../out/findings/F24/clips/214715-api-69.wav) |
| N-12 | en-IN | Emergency: 9 mm pistol. | none | Emergency nine millimeter pistol | [214715-api-70.wav](../../out/findings/F24/clips/214715-api-70.wav) |
| N-12 | en-IN | Emergency: 12-15 men. | none | Emergency one two one five men | [214715-api-71.wav](../../out/findings/F24/clips/214715-api-71.wav) |
| N-12 | en-IN | Emergency: Helpline 1930. | none | Emergency Helpline one nine three zero | [214715-api-72.wav](../../out/findings/F24/clips/214715-api-72.wav) |
| N-13 | hi-IN | आपातकाल: FIR No. 0045/2026. | none | आपातकाल एफ आई आर एन ओ शून्य शून्य चार पाँच बाई दो हज़ार छब्बीस | [214715-api-73.wav](../../out/findings/F24/clips/214715-api-73.wav) |
| N-13 | hi-IN | आपातकाल: Section 302. | none | आपातकाल सेक्शन तीन सौ दो। | [214715-api-74.wav](../../out/findings/F24/clips/214715-api-74.wav) |
| N-13 | hi-IN | आपातकाल: MH 12 DE 0001. | none | आपातकाल एम एच एक दो डी ई शून्य शून्य शून्य एक। | [214715-api-75.wav](../../out/findings/F24/clips/214715-api-75.wav) |
| N-13 | hi-IN | आपातकाल: 9 mm pistol. | none | आपातकाल नौ मिलीमीटर पिस्टल। | [214715-api-76.wav](../../out/findings/F24/clips/214715-api-76.wav) |
| N-13 | hi-IN | आपातकाल: 12-15 men. | none | आपातकाल एक दो एक पाँच मैन। | [214715-api-77.wav](../../out/findings/F24/clips/214715-api-77.wav) |
| N-13 | hi-IN | आपातकाल: Helpline 1930. | none | आपातकाल हेल्पलाइन एक नौ तीन शून्य | [214715-api-78.wav](../../out/findings/F24/clips/214715-api-78.wav) |
| N-14 | bn-IN | জরুরি: FIR No. 0045/2026. | none | জরুরি এফ আই আর নো শূন্য শূন্য চার পাঁচ বাই দুই হাজার ছাব্বিশ | [214715-api-79.wav](../../out/findings/F24/clips/214715-api-79.wav) |
| N-14 | bn-IN | জরুরি: Section 302. | none | জরুরি সেকশন তিনশো দুই। | [214715-api-80.wav](../../out/findings/F24/clips/214715-api-80.wav) |
| N-14 | bn-IN | জরুরি: MH 12 DE 0001. | none | জরুরি এম এইচ এক দুই ডি ই শূন্য শূন্য শূন্য এক | [214715-api-81.wav](../../out/findings/F24/clips/214715-api-81.wav) |
| N-14 | bn-IN | জরুরি: 9 mm pistol. | none | জরুরি নয় মিলিমিটার পিস্তল | [214715-api-82.wav](../../out/findings/F24/clips/214715-api-82.wav) |
| N-14 | bn-IN | জরুরি: 12-15 men. | none | জরুরি এক দুই এক পাঁচ মেন | [214715-api-83.wav](../../out/findings/F24/clips/214715-api-83.wav) |
| N-14 | bn-IN | জরুরি: Helpline 1930. | none | জরুরি হেল্পলাইন এক নয় তিন শূন্য | [214715-api-84.wav](../../out/findings/F24/clips/214715-api-84.wav) |
| N-15 | ta-IN | அவசரம்: FIR No. 0045/2026. | none | அவசரம் ஃபைவ் ஆர் நைன் பூஜ்ஜியம் பூஜ்ஜியம் நான்கு ஐந்து பை இரண்டாயிரத்து இருபத்து ஆறு | [214715-api-85.wav](../../out/findings/F24/clips/214715-api-85.wav) |
| N-15 | ta-IN | அவசரம்: Section 302. | none | அவசரம் செக்ஷன் முந்நூற்று இரண்டு | [214715-api-86.wav](../../out/findings/F24/clips/214715-api-86.wav) |
| N-15 | ta-IN | அவசரம்: MH 12 DE 0001. | none | அவசரம் எம்எச் ஒன்று இரண்டு டிஇ பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம் ஒன்று | [214715-api-87.wav](../../out/findings/F24/clips/214715-api-87.wav) |
| N-15 | ta-IN | அவசரம்: 9 mm pistol. | none | அவசரம் ஒன்பது மில்லிமீட்டர் பிஸ்டல் | [214715-api-88.wav](../../out/findings/F24/clips/214715-api-88.wav) |
| N-15 | ta-IN | அவசரம்: 12-15 men. | none | அவசரம் ஒன்று இரண்டு ஒன்று ஐந்து மென் | [214715-api-89.wav](../../out/findings/F24/clips/214715-api-89.wav) |
| N-15 | ta-IN | அவசரம்: Helpline 1930. | none | அவசரம் ஹெல்ப்லைன் ஒன்று ஒன்பது மூன்று பூஜ்ஜியம் | [214715-api-90.wav](../../out/findings/F24/clips/214715-api-90.wav) |
| N-16 | te-IN | అత్యవసరం: FIR No. 0045/2026. | none | అత్యవసరం ఎఫ్ఐఆర్ న సున్నా సున్నా నాలుగు ఐదు బై రెండువేల ఇరవై ఆరు | [214715-api-91.wav](../../out/findings/F24/clips/214715-api-91.wav) |
| N-16 | te-IN | అత్యవసరం: Section 302. | none | అత్యవసరం సెక్షన్ మూడు వందల రెండు | [214715-api-92.wav](../../out/findings/F24/clips/214715-api-92.wav) |
| N-16 | te-IN | అత్యవసరం: MH 12 DE 0001. | none | అత్యవసరం ఎంహెచ్ ఒకటి రెండు డి ఈ సున్నా సున్నా సున్నా ఒకటి | [214715-api-93.wav](../../out/findings/F24/clips/214715-api-93.wav) |
| N-16 | te-IN | అత్యవసరం: 9 mm pistol. | none | అత్యవసరం తొమ్మిది మిల్లీమీటర్ పిస్టల్ | [214715-api-94.wav](../../out/findings/F24/clips/214715-api-94.wav) |
| N-16 | te-IN | అత్యవసరం: 12-15 men. | none | అత్యవసరం ఒకటి రెండు ఒకటి ఐదు మెన్ | [214715-api-95.wav](../../out/findings/F24/clips/214715-api-95.wav) |
| N-16 | te-IN | అత్యవసరం: Helpline 1930. | none | అత్యవసరం హెల్ప్‌లైన్ ఒకటి తొమ్మిది మూడు సున్నా | [214715-api-96.wav](../../out/findings/F24/clips/214715-api-96.wav) |
| N-17 | gu-IN | કટોકટી: FIR No. 0045/2026. | none | કટોકટી એફ આઈ આર નંબર શૂન્ય શૂન્ય ચાર પાંચ બાય બે હજાર છવ્વીસ | [214715-api-97.wav](../../out/findings/F24/clips/214715-api-97.wav) |
| N-17 | gu-IN | કટોકટી: Section 302. | none | કટોકટી સેક્શન ત્રણસો બે | [214715-api-98.wav](../../out/findings/F24/clips/214715-api-98.wav) |
| N-17 | gu-IN | કટોકટી: MH 12 DE 0001. | none | કટોકટી એમ એચ એક બે ડી ઈ શૂન્ય શૂન્ય શૂન્ય એક | [214715-api-99.wav](../../out/findings/F24/clips/214715-api-99.wav) |
| N-17 | gu-IN | કટોકટી: 9 mm pistol. | none | કટોકટી નવ મિલીમીટર પિસ્ટલ | [214715-api-100.wav](../../out/findings/F24/clips/214715-api-100.wav) |
| N-17 | gu-IN | કટોકટી: 12-15 men. | none | કટોકટી એક બે એક પાંચ મેન | [214715-api-101.wav](../../out/findings/F24/clips/214715-api-101.wav) |
| N-17 | gu-IN | કટોકટી: Helpline 1930. | none | કટોકટી હેલ્પલાઇન એક નવ ત્રણ શૂન્ય | [214715-api-102.wav](../../out/findings/F24/clips/214715-api-102.wav) |
| N-18 | kn-IN | ತುರ್ತು: FIR No. 0045/2026. | none | ತುರ್ತು ಎಫ್ ಐ ಆರ್ ನಂಬರ್ ಸೊನ್ನೆ ಸೊನ್ನೆ ನಾಲ್ಕು ಐದು ಬೈ ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತಾರು | [214715-api-103.wav](../../out/findings/F24/clips/214715-api-103.wav) |
| N-18 | kn-IN | ತುರ್ತು: Section 302. | none | ತುರ್ತು ಸೆಕ್ಷನ್ ಮುನ್ನೂರೆರಡು | [214715-api-104.wav](../../out/findings/F24/clips/214715-api-104.wav) |
| N-18 | kn-IN | ತುರ್ತು: MH 12 DE 0001. | none | ತುರ್ತು ಎಂ ಎಚ್ ಒಂದು ಎರಡು ಡಿ ಇ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಒಂದು | [214715-api-105.wav](../../out/findings/F24/clips/214715-api-105.wav) |
| N-18 | kn-IN | ತುರ್ತು: 9 mm pistol. | none | ತುರ್ತು ಒಂಬತ್ತು ಮಿಲಿಮೀಟರ್ ಪಿಸ್ಟಲ್ | [214715-api-106.wav](../../out/findings/F24/clips/214715-api-106.wav) |
| N-18 | kn-IN | ತುರ್ತು: 12-15 men. | none | ತುರ್ತು ಒಂದು ಎರಡು ಒಂದು ಐದು | [214715-api-107.wav](../../out/findings/F24/clips/214715-api-107.wav) |
| N-18 | kn-IN | ತುರ್ತು: Helpline 1930. | none | ತುರ್ತು ಹೆಲ್ಪ್ಲೈನ್ ಒಂದು ಒಂಬತ್ತು ಮೂರು ಸೊನ್ನೆ | [214715-api-108.wav](../../out/findings/F24/clips/214715-api-108.wav) |
| N-19 | ml-IN | അടിയന്തരം: FIR No. 0045/2026. | none | അടിയന്തരം എഫ് ഐ ആർ എൻ ഒ ബോബില ദ ദി അഞ്ച് ആൻഡ് എയ്റ്റ് ആർ ദ ഡേറ്റ് ഇരുപത്തി ആറ് | [214715-api-109.wav](../../out/findings/F24/clips/214715-api-109.wav) |
| N-19 | ml-IN | അടിയന്തരം: Section 302. | none | അടിയന്തരം സെക്ഷൻ മുന്നൂറ്റി രണ്ട് | [214715-api-110.wav](../../out/findings/F24/clips/214715-api-110.wav) |
| N-19 | ml-IN | അടിയന്തരം: MH 12 DE 0001. | none | അടിയന്തരം എം എച്ച് ഒന്ന് രണ്ട് ഡി ഇ പൂജ്യം പൂജ്യം പൂജ്യം ഒന്ന് | [214715-api-111.wav](../../out/findings/F24/clips/214715-api-111.wav) |
| N-19 | ml-IN | അടിയന്തരം: 9 mm pistol. | none | അടിയന്തരം ഒമ്പത് മില്ലിമീറ്റർ പിസ്റ്റൾ | [214715-api-112.wav](../../out/findings/F24/clips/214715-api-112.wav) |
| N-19 | ml-IN | അടിയന്തരം: 12-15 men. | none | അടിയന്തരം ഒന്ന് രണ്ട് ഒന്ന് അഞ്ച് മെൻ | [214715-api-113.wav](../../out/findings/F24/clips/214715-api-113.wav) |
| N-19 | ml-IN | അടിയന്തരം: Helpline 1930. | none | അടിയന്തരം ഹെൽപ്പ് ലൈൻ ഒന്ന് ഒമ്പത് മൂന്ന് പൂജ്യം | [214715-api-114.wav](../../out/findings/F24/clips/214715-api-114.wav) |
| N-20 | mr-IN | आणीबाणी: FIR No. 0045/2026. | none | आणीबाणी फियरारनोम शून्य शून्य चार पाच बाय दोन हजार सव्वीस | [214715-api-115.wav](../../out/findings/F24/clips/214715-api-115.wav) |
| N-20 | mr-IN | आणीबाणी: Section 302. | none | आणीबाणी सेक्शन तीनशे दोन | [214715-api-116.wav](../../out/findings/F24/clips/214715-api-116.wav) |
| N-20 | mr-IN | आणीबाणी: MH 12 DE 0001. | none | आणीबाणी एम एच एक दोन डी ई शून्य शून्य शून्य एक | [214715-api-117.wav](../../out/findings/F24/clips/214715-api-117.wav) |
| N-20 | mr-IN | आणीबाणी: 9 mm pistol. | none | आणीबाणी नऊ मिलिमीटर पिस्टोल | [214715-api-118.wav](../../out/findings/F24/clips/214715-api-118.wav) |
| N-20 | mr-IN | आणीबाणी: 12-15 men. | none | आणीबाणी एक दोन एक पाच मेन | [214715-api-119.wav](../../out/findings/F24/clips/214715-api-119.wav) |
| N-20 | mr-IN | आणीबाणी: Helpline 1930. | none | आणीबाणी हेल्पलाईन एक नऊ तीन शून्य | [214715-api-120.wav](../../out/findings/F24/clips/214715-api-120.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: FIR No. 0045/2026. | none | ਐਮਰਜੈਂਸੀ ਐਫ ਆਈ ਆਰ ਨੌਂ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਚਾਰ ਪੰਜ ਬਾਏ ਦੋ ਹਜ਼ਾਰ ਛੱਬੀ। | [214715-api-121.wav](../../out/findings/F24/clips/214715-api-121.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: Section 302. | none | ਐਮਰਜੈਂਸੀ ਸੈਕਸ਼ਨ ਤਿੰਨ ਸੌ ਦੋ। | [214715-api-122.wav](../../out/findings/F24/clips/214715-api-122.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: MH 12 DE 0001. | none | ਐਮਰਜੈਂਸੀ ਐਮ ਐਚ ਇੱਕ ਦੋ ਡੀ ਈ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਇੱਕ। | [214715-api-123.wav](../../out/findings/F24/clips/214715-api-123.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: 9 mm pistol. | none | ਐਮਰਜੈਂਸੀ ਨੌ ਮਿਲੀਮੀਟਰ ਪਿਸਟਲ | [214715-api-124.wav](../../out/findings/F24/clips/214715-api-124.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: 12-15 men. | none | ਐਮਰਜੈਂਸੀ ਇੱਕ ਦੋ ਇੱਕ ਪੰਜ ਮੈਨ। | [214715-api-125.wav](../../out/findings/F24/clips/214715-api-125.wav) |
| N-21 | pa-IN | ਐਮਰਜੈਂਸੀ: Helpline 1930. | none | ਐਮਰਜੈਂਸੀ ਹੈਲਪਲਾਈਨ ਇੱਕ ਨੌਂ ਤਿੰਨ ਸਿਫ਼ਰ। | [214715-api-126.wav](../../out/findings/F24/clips/214715-api-126.wav) |
| N-22 | od-IN | ଜରୁରୀ: FIR No. 0045/2026. | none | ଜରୁରୀ ଏଫ୍ ଆଇ ଆର୍ ନମ୍ବର ଶୂନ ଶୂନ ଚାରି ପାଞ୍ଚ ବାଇ ଦୁଇ ହଜାର ଛବିଶ | [214715-api-127.wav](../../out/findings/F24/clips/214715-api-127.wav) |
| N-22 | od-IN | ଜରୁରୀ: Section 302. | none | ଜରୁରୀ ସେକ୍ସନ୍ ତିନିଶହ ଦୁଇ | [214715-api-128.wav](../../out/findings/F24/clips/214715-api-128.wav) |
| N-22 | od-IN | ଜରୁରୀ: MH 12 DE 0001. | none | ଜରୁରୀ ଏମ୍ ଏଚ୍ ଏକ ଦୁଇ ଡି ଇ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଏକ | [214715-api-129.wav](../../out/findings/F24/clips/214715-api-129.wav) |
| N-22 | od-IN | ଜରୁରୀ: 9 mm pistol. | none | ଜରୁରୀ ନଅ ମିଲିମିଟର ପିଷ୍ଟୋଲ | [214715-api-130.wav](../../out/findings/F24/clips/214715-api-130.wav) |
| N-22 | od-IN | ଜରୁରୀ: 12-15 men. | none | ଜରୁରୀ ଏକ ଦୁଇ ଏକ ପାଞ୍ଚ ମେନ୍ | [214715-api-131.wav](../../out/findings/F24/clips/214715-api-131.wav) |
| N-22 | od-IN | ଜରୁରୀ: Helpline 1930. | none | ଜରୁରୀ ହେଲ୍ପଲାଇନ୍ ଏକ ନଅ ତିନି ଶୂନ୍ୟ | [214715-api-132.wav](../../out/findings/F24/clips/214715-api-132.wav) |
| N-2 | en-IN | Emergency: FIR 0045/2026. | none | Emergency F I R zero zero four five by twenty twenty six | [220458-api-7.wav](../../out/findings/F24/clips/220458-api-7.wav) |
| N-2 | en-IN | Emergency: FIR No. 0045/2026. | none | Emergency F I R N o zero zero four five by twenty twenty six | [220458-api-8.wav](../../out/findings/F24/clips/220458-api-8.wav) |
| N-4 | hi-IN | आपातकाल: FIR 0045/2026. | none | आपातकाल एफ आई आर शून्य शून्य चार पाँच बाई दो हज़ार छब्बीस। | [220458-api-15.wav](../../out/findings/F24/clips/220458-api-15.wav) |
| N-4 | hi-IN | आपातकाल: FIR No. 0045/2026. | none | आपातकाल एफ आई आर नौ शून्य शून्य चार पाँच बाई दो हज़ार छब्बीस। | [220458-api-16.wav](../../out/findings/F24/clips/220458-api-16.wav) |
| N-6 | bn-IN | জরুরি: FIR 0045/2026. | none | জরুরি এফআইআর শূন্য শূন্য চার পাঁচ বাই দুই হাজার ছাব্বিশ | [220458-api-25.wav](../../out/findings/F24/clips/220458-api-25.wav) |
| N-6 | bn-IN | জরুরি: FIR No. 0045/2026. | none | জরুরি এফ আই আর ন শূন্য শূন্য চার পাঁচ বাই দুই হাজার ছাব্বিশ | [220458-api-26.wav](../../out/findings/F24/clips/220458-api-26.wav) |
| N-8 | ta-IN | அவசரம்: FIR 0045/2026. | none | அவசரம் எஃப் ஐ ஆர் பூஜ்ஜியம் பூஜ்ஜியம் நான்கு ஐந்து பை இரண்டாயிரத்து இருபத்து ஆறு | [220458-api-33.wav](../../out/findings/F24/clips/220458-api-33.wav) |
| N-8 | ta-IN | அவசரம்: FIR No. 0045/2026. | none | அவசரம் எஃப்ஐஆர் நோ பூஜ்ஜியம் பூஜ்ஜியம் நான்கு ஐந்து பை இரண்டாயிரத்து இருபத்து ஆறு | [220458-api-34.wav](../../out/findings/F24/clips/220458-api-34.wav) |
| N-10 | te-IN | అత్యవసరం: FIR 0045/2026. | none | అత్యవసరం ఎఫ్ఐఆర్ సున్నా సున్నా నాలుగు ఐదు బై రెండువేల ఇరవై ఆరు | [220458-api-41.wav](../../out/findings/F24/clips/220458-api-41.wav) |
| N-10 | te-IN | అత్యవసరం: FIR No. 0045/2026. | none | అత్యవసరం ఎఫ్ఐఆర్ను సున్నా సున్నా నాలుగు ఐదు బై రెండువేల ఇరవై ఆరు | [220458-api-42.wav](../../out/findings/F24/clips/220458-api-42.wav) |
| N-12 | gu-IN | કટોકટી: FIR 0045/2026. | none | કટોકટી એફ આઈ આર શૂન્ય શૂન્ય ચાર પાંચ બાય બે હજાર છવ્વીસ | [220458-api-49.wav](../../out/findings/F24/clips/220458-api-49.wav) |
| N-12 | gu-IN | કટોકટી: FIR No. 0045/2026. | none | કટોકટી એફઆઈઆર નંબર શૂન્ય શૂન્ય ચાર પાંચ બાય બે હજાર છવ્વીસ | [220458-api-50.wav](../../out/findings/F24/clips/220458-api-50.wav) |
| N-14 | kn-IN | ತುರ್ತು: FIR 0045/2026. | none | ತುರ್ತು ಎಫ್ ಐ ಆರ್ ರೂ ಸೊನ್ನೆ ಸೊನ್ನೆ ನಾಲ್ಕು ಐದು ಬೈ ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತಾರು | [220458-api-57.wav](../../out/findings/F24/clips/220458-api-57.wav) |
| N-14 | kn-IN | ತುರ್ತು: FIR No. 0045/2026. | none | ತುರ್ತು ಎಫ್ ಐ ಆರ್ ನಂಬರ್ ಸೊನ್ನೆ ಸೊನ್ನೆ ನಾಲ್ಕು ಐದು ಬೈ ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತಾರು | [220458-api-58.wav](../../out/findings/F24/clips/220458-api-58.wav) |
| N-16 | ml-IN | അടിയന്തരം: FIR 0045/2026. | none | അടിയന്തരം എഫ് ഐ ആർ പൂജ്യം പൂജ്യം നാല് അഞ്ച് ബൈ രണ്ടായിരത്തി ഇരുപത്തി ആറ് | [220458-api-65.wav](../../out/findings/F24/clips/220458-api-65.wav) |
| N-16 | ml-IN | അടിയന്തരം: FIR No. 0045/2026. | none | അടിയന്തരം എഫ് ഐ ആർ നമ്പർ പൂജ്യം പൂജ്യം നാല് അഞ്ച് ബൈ രണ്ടായിരത്തി ഇരുപത്തി ആറ് | [220458-api-66.wav](../../out/findings/F24/clips/220458-api-66.wav) |
| N-18 | mr-IN | आणीबाणी: FIR 0045/2026. | none | आणीबाणी एफ आय आर शून्य शून्य चार पाच बाय दोन हजार सव्वीस | [220458-api-73.wav](../../out/findings/F24/clips/220458-api-73.wav) |
| N-18 | mr-IN | आणीबाणी: FIR No. 0045/2026. | none | आणीबाणी फियार्नोमा शून्य शून्य चार पाच बाय दोन हजार सव्वीस | [220458-api-74.wav](../../out/findings/F24/clips/220458-api-74.wav) |
| N-20 | pa-IN | ਐਮਰਜੈਂਸੀ: FIR 0045/2026. | none | ਐਮਰਜੈਂਸੀ ਐੱਫ ਆਈ ਆਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਚਾਰ ਪੰਜ ਬਾਈ ਦੋ ਹਜ਼ਾਰ ਛੱਬੀ। | [220458-api-81.wav](../../out/findings/F24/clips/220458-api-81.wav) |
| N-20 | pa-IN | ਐਮਰਜੈਂਸੀ: FIR No. 0045/2026. | none | ਐਮਰਜੈਂਸੀ ਐਫ ਆਈ ਆਰ ਨੌਂ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਚਾਰ ਪੰਜ ਬਾਈ ਦੋ ਹਜ਼ਾਰ ਛੱਬੀ। | [220458-api-82.wav](../../out/findings/F24/clips/220458-api-82.wav) |
| N-22 | od-IN | ଜରୁରୀ: FIR 0045/2026. | none | ଜରୁରୀ ଏଫ୍ ଆଇ ଆର୍ ଶୂନ ଶୂନ ଚାରି ପାଞ୍ଚ ବାଇ ଦୁଇ ହଜାର ଛବିଶ | [220458-api-91.wav](../../out/findings/F24/clips/220458-api-91.wav) |
| N-22 | od-IN | ଜରୁରୀ: FIR No. 0045/2026. | none | ଜରୁରୀ ଏଫ୍ ଆଇ ଆର୍ ନଅ ଶୂନ ଶୂନ ଚାରି ପାଞ୍ଚ ବାଇ ଦୁଇ ହଜାର ଛବିଶ | [220458-api-92.wav](../../out/findings/F24/clips/220458-api-92.wav) |

## F25. A minus before the rupee sign is silent

**Severity: Critical.** 'Your balance is -₹500' is said as 'Your balance is five hundred rupees', so a debt sounds like money in the account. All 11 languages, two voices (Tamil: one voice), repeated. '-Rs.500', '- ₹500', '-$20', '–₹75' and '-₹1.5 lakh' lose it too. '₹-500' and '-2%' keep the minus. Different from F20: this is the plain hyphen of a keyboard.

Source runs: `skill-1798495070620-1` (2026-12-29-032750-api-live), `skill-1798494727062-1` (2026-12-29-032207-api-live), `skill-1798495067986-1` (2026-12-29-032747-api-live). Every request and reply: [F25/evidence.json](F25/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | Your balance is -₹500. | none | Your balance is five hundred rupees. | [032750-api-1.wav](../../out/findings/F25/clips/032750-api-1.wav) |
| N-1 | en-IN | Your balance is -₹1,200. | none | Your balance is one thousand two hundred rupees. | [032750-api-2.wav](../../out/findings/F25/clips/032750-api-2.wav) |
| N-1 | en-IN | Your balance is –₹75. | none | Your balance is seventy five rupees | [032750-api-3.wav](../../out/findings/F25/clips/032750-api-3.wav) |
| N-1 | en-IN | Your balance is -₹500. | none | Your balance is five hundred rupees. | [032750-api-4.wav](../../out/findings/F25/clips/032750-api-4.wav) |
| N-1 | en-IN | Your balance is -₹1,200. | none | Your balance is one thousand two hundred rupees. | [032750-api-5.wav](../../out/findings/F25/clips/032750-api-5.wav) |
| N-1 | en-IN | Your balance is –₹75. | none | Your balance is seventy five rupees. | [032750-api-6.wav](../../out/findings/F25/clips/032750-api-6.wav) |
| N-2 | hi-IN | आपका बैलेंस -₹500 है। | none | आपका बैलेंस पाँच सौ रुपये है। | [032750-api-13.wav](../../out/findings/F25/clips/032750-api-13.wav) |
| N-2 | hi-IN | आपका बैलेंस -₹1,200 है। | none | आपका बैलेंस एक हज़ार दो सौ रुपये है। | [032750-api-14.wav](../../out/findings/F25/clips/032750-api-14.wav) |
| N-2 | hi-IN | आपका बैलेंस –₹75 है। | none | आपका बैलेंस पचहत्तर रुपये है। | [032750-api-15.wav](../../out/findings/F25/clips/032750-api-15.wav) |
| N-2 | hi-IN | आपका बैलेंस -₹500 है। | none | आपका बैलेंस पाँच सौ रुपये है। | [032750-api-16.wav](../../out/findings/F25/clips/032750-api-16.wav) |
| N-2 | hi-IN | आपका बैलेंस -₹1,200 है। | none | आपका बैलेंस एक हज़ार दो सौ रुपये है। | [032750-api-17.wav](../../out/findings/F25/clips/032750-api-17.wav) |
| N-2 | hi-IN | आपका बैलेंस –₹75 है। | none | आपका बैलेंस पचहत्तर रुपये है। | [032750-api-18.wav](../../out/findings/F25/clips/032750-api-18.wav) |
| N-3 | ta-IN | உங்கள் இருப்பு -₹500. | none | உங்கள் இருப்பு ஐநூறு ருபீஸ் | [032750-api-25.wav](../../out/findings/F25/clips/032750-api-25.wav) |
| N-3 | ta-IN | உங்கள் இருப்பு -₹1,200. | none | உங்கள் இருப்பு ஆயிரத்து இருநூறு ருபீஸ் | [032750-api-26.wav](../../out/findings/F25/clips/032750-api-26.wav) |
| N-3 | ta-IN | உங்கள் இருப்பு –₹75. | none | உங்கள் இருப்பு எழுபத்து ஐந்து ருபீஸ் | [032750-api-27.wav](../../out/findings/F25/clips/032750-api-27.wav) |
| N-3 | ta-IN | உங்கள் இருப்பு -₹500. | none | உங்கள் இருப்பு ஐநூறு ருபீஸ் | [032750-api-28.wav](../../out/findings/F25/clips/032750-api-28.wav) |
| N-3 | ta-IN | உங்கள் இருப்பு -₹1,200. | none | உங்கள் இருப்பு ஆயிரத்து இருநூறு ருபீஸ் | [032750-api-29.wav](../../out/findings/F25/clips/032750-api-29.wav) |
| N-3 | ta-IN | உங்கள் இருப்பு –₹75. | none | உங்கள் இருப்பு எழுபத்து ஐந்து ருபீஸ் | [032750-api-30.wav](../../out/findings/F25/clips/032750-api-30.wav) |
| N-4 | te-IN | మీ బ్యాలెన్స్ -₹500. | none | మీ బ్యాలెన్స్ ఐదు వందలు రూపీస్ | [032750-api-37.wav](../../out/findings/F25/clips/032750-api-37.wav) |
| N-4 | te-IN | మీ బ్యాలెన్స్ -₹1,200. | none | మీ బ్యాలెన్స్ ఒక వెయ్యి రెండు వందలు రూపీస్ | [032750-api-38.wav](../../out/findings/F25/clips/032750-api-38.wav) |
| N-4 | te-IN | మీ బ్యాలెన్స్ –₹75. | none | మీ బ్యాలెన్స్ డెబ్బై ఐదు రూపీస్ | [032750-api-39.wav](../../out/findings/F25/clips/032750-api-39.wav) |
| N-4 | te-IN | మీ బ్యాలెన్స్ -₹500. | none | మీ బ్యాలెన్స్ ఐదు వందల రూపీస్ | [032750-api-40.wav](../../out/findings/F25/clips/032750-api-40.wav) |
| N-4 | te-IN | మీ బ్యాలెన్స్ -₹1,200. | none | మీ బ్యాలెన్సు ఒక వెయ్యి రెండు వందలు రూపీస్ | [032750-api-41.wav](../../out/findings/F25/clips/032750-api-41.wav) |
| N-4 | te-IN | మీ బ్యాలెన్స్ –₹75. | none | మీ బ్యాలెన్స్ డెబ్భై ఐదు రూపీస్ | [032750-api-42.wav](../../out/findings/F25/clips/032750-api-42.wav) |
| N-5 | bn-IN | আপনার ব্যালেন্স -₹500। | none | আপনার ব্যালেন্স পাঁচশো রুপিজ। | [032750-api-49.wav](../../out/findings/F25/clips/032750-api-49.wav) |
| N-5 | bn-IN | আপনার ব্যালেন্স -₹1,200। | none | আপনার ব্যালেন্স এক হাজার দুশো রুপিজ | [032750-api-50.wav](../../out/findings/F25/clips/032750-api-50.wav) |
| N-5 | bn-IN | আপনার ব্যালেন্স –₹75। | none | আপনার ব্যালেন্স পঁচাত্তর রুপিস। | [032750-api-51.wav](../../out/findings/F25/clips/032750-api-51.wav) |
| N-5 | bn-IN | আপনার ব্যালেন্স -₹500। | none | আপনার ব্যালেন্স পাঁচশো রুপিজ | [032750-api-52.wav](../../out/findings/F25/clips/032750-api-52.wav) |
| N-5 | bn-IN | আপনার ব্যালেন্স -₹1,200। | none | আপনার ব্যালেন্স এক হাজার দুশো রুপিজ। | [032750-api-53.wav](../../out/findings/F25/clips/032750-api-53.wav) |
| N-5 | bn-IN | আপনার ব্যালেন্স –₹75। | none | আপনার ব্যালেন্স পঁচাত্তর রুপিজ। | [032750-api-54.wav](../../out/findings/F25/clips/032750-api-54.wav) |
| N-6 | kn-IN | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ -₹500. | none | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ ಐನೂರು ರುಪೀಸ್ | [032750-api-61.wav](../../out/findings/F25/clips/032750-api-61.wav) |
| N-6 | kn-IN | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ -₹1,200. | none | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ ಒಂದು ಸಾವಿರದ ಇನ್ನೂರು ರುಪೀಸ್ | [032750-api-62.wav](../../out/findings/F25/clips/032750-api-62.wav) |
| N-6 | kn-IN | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ –₹75. | none | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ ಎಪ್ಪತ್ತೈದು ರುಪೀಸ್ | [032750-api-63.wav](../../out/findings/F25/clips/032750-api-63.wav) |
| N-6 | kn-IN | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ -₹500. | none | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ ಐನೂರು ರುಪೀಸ್ | [032750-api-64.wav](../../out/findings/F25/clips/032750-api-64.wav) |
| N-6 | kn-IN | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ -₹1,200. | none | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ ಒಂದು ಸಾವಿರದ ಇನ್ನೂರು ರುಪೀಸ್ | [032750-api-65.wav](../../out/findings/F25/clips/032750-api-65.wav) |
| N-6 | kn-IN | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ –₹75. | none | ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ ಎಪ್ಪತ್ತೈದು ರುಪೀಸ್ | [032750-api-66.wav](../../out/findings/F25/clips/032750-api-66.wav) |
| N-7 | ml-IN | നിങ്ങളുടെ ബാലൻസ് -₹500. | none | നിങ്ങളുടെ ബാലൻസ് അഞ്ഞൂറ് റുപ്പീസ് | [032750-api-73.wav](../../out/findings/F25/clips/032750-api-73.wav) |
| N-7 | ml-IN | നിങ്ങളുടെ ബാലൻസ് -₹1,200. | none | നിങ്ങളുടെ ബാലൻസ് ആയിരത്തി ഇരുന്നൂറ് റുപ്പീസ് | [032750-api-74.wav](../../out/findings/F25/clips/032750-api-74.wav) |
| N-7 | ml-IN | നിങ്ങളുടെ ബാലൻസ് –₹75. | none | നിങ്ങളുടെ ബാലൻസ് എഴുപത്തി അഞ്ച് റുപ്പീസ് | [032750-api-75.wav](../../out/findings/F25/clips/032750-api-75.wav) |
| N-7 | ml-IN | നിങ്ങളുടെ ബാലൻസ് -₹500. | none | നിങ്ങളുടെ ബാലൻസ് അഞ്ഞൂറ് റുപ്പീസ് | [032750-api-76.wav](../../out/findings/F25/clips/032750-api-76.wav) |
| N-7 | ml-IN | നിങ്ങളുടെ ബാലൻസ് -₹1,200. | none | നിങ്ങളുടെ ബാലൻസ് ആയിരത്തി ഇരുന്നൂറ് റുപ്പീസ് | [032750-api-77.wav](../../out/findings/F25/clips/032750-api-77.wav) |
| N-7 | ml-IN | നിങ്ങളുടെ ബാലൻസ് –₹75. | none | നിങ്ങളുടെ ബാലൻസ് എഴുപത്തി അഞ്ച് റുപ്പീസ് | [032750-api-78.wav](../../out/findings/F25/clips/032750-api-78.wav) |
| N-8 | mr-IN | तुमची शिल्लक -₹500 आहे. | none | तुमची शिल्लक पाचशे रुपीज आहे | [032750-api-85.wav](../../out/findings/F25/clips/032750-api-85.wav) |
| N-8 | mr-IN | तुमची शिल्लक -₹1,200 आहे. | none | तुमची शिल्लक एक हजार दोनशे रुपीज आहे | [032750-api-86.wav](../../out/findings/F25/clips/032750-api-86.wav) |
| N-8 | mr-IN | तुमची शिल्लक –₹75 आहे. | none | तुमची शिल्लक पंच्याहत्तर रुपीज आहे | [032750-api-87.wav](../../out/findings/F25/clips/032750-api-87.wav) |
| N-8 | mr-IN | तुमची शिल्लक -₹500 आहे. | none | तुमची शिल्लक पाचशे रुपीज आहे | [032750-api-88.wav](../../out/findings/F25/clips/032750-api-88.wav) |
| N-8 | mr-IN | तुमची शिल्लक -₹1,200 आहे. | none | तुमची शिल्लक एक हजार दोनशे रुपीज आहे | [032750-api-89.wav](../../out/findings/F25/clips/032750-api-89.wav) |
| N-8 | mr-IN | तुमची शिल्लक –₹75 आहे. | none | तुमची शिल्लक पंच्याहत्तर रुपीज आहे | [032750-api-90.wav](../../out/findings/F25/clips/032750-api-90.wav) |
| N-9 | gu-IN | તમારું બેલેન્સ -₹500 છે. | none | તમારું બેલેન્સ પાંચસો રૂપીસ છે | [032750-api-97.wav](../../out/findings/F25/clips/032750-api-97.wav) |
| N-9 | gu-IN | તમારું બેલેન્સ -₹1,200 છે. | none | તમારું બેલેન્સ એક હજાર બસો રૂપીસ છે | [032750-api-98.wav](../../out/findings/F25/clips/032750-api-98.wav) |
| N-9 | gu-IN | તમારું બેલેન્સ –₹75 છે. | none | તમારું બેલેન્સ પંચોતેર રૂપીસ છે | [032750-api-99.wav](../../out/findings/F25/clips/032750-api-99.wav) |
| N-9 | gu-IN | તમારું બેલેન્સ -₹500 છે. | none | તમારું બેલેન્સ પાંચસો રૂપીસ છે | [032750-api-100.wav](../../out/findings/F25/clips/032750-api-100.wav) |
| N-9 | gu-IN | તમારું બેલેન્સ -₹1,200 છે. | none | તમારું બેલેન્સ એક હજાર બસો રૂપીસ છે | [032750-api-101.wav](../../out/findings/F25/clips/032750-api-101.wav) |
| N-9 | gu-IN | તમારું બેલેન્સ –₹75 છે. | none | તમારું બેલેન્સ પંચોતેર રૂપીસ છે | [032750-api-102.wav](../../out/findings/F25/clips/032750-api-102.wav) |
| N-10 | pa-IN | ਤੁਹਾਡਾ ਬੈਲੇਂਸ -₹500 ਹੈ। | none | ਤੁਹਾਡਾ ਬੈਲੇਂਸ ਪੰਜ ਸੌ ਰੁਪੀਸ ਹੈ। | [032750-api-109.wav](../../out/findings/F25/clips/032750-api-109.wav) |
| N-10 | pa-IN | ਤੁਹਾਡਾ ਬੈਲੇਂਸ -₹1,200 ਹੈ। | none | ਤੁਹਾਡਾ ਬੈਲੇਂਸ ਇੱਕ ਹਜ਼ਾਰ ਦੋ ਸੌ ਰੁਪੀਸ ਹੈ। | [032750-api-110.wav](../../out/findings/F25/clips/032750-api-110.wav) |
| N-10 | pa-IN | ਤੁਹਾਡਾ ਬੈਲੇਂਸ –₹75 ਹੈ। | none | ਤੁਹਾਡਾ ਬੈਲੇਂਸ ਪਛਹੱਤ ਰੁਪੀਸ ਹੈ। | [032750-api-111.wav](../../out/findings/F25/clips/032750-api-111.wav) |
| N-10 | pa-IN | ਤੁਹਾਡਾ ਬੈਲੇਂਸ -₹500 ਹੈ। | none | ਤੁਹਾਡਾ ਬੈਲੇਂਸ ਪੰਜ ਸੌ ਰੁਪੀਸ ਹੈ | [032750-api-112.wav](../../out/findings/F25/clips/032750-api-112.wav) |
| N-10 | pa-IN | ਤੁਹਾਡਾ ਬੈਲੇਂਸ -₹1,200 ਹੈ। | none | ਤੁਹਾਡਾ ਬੈਲੇਂਸ ਇੱਕ ਹਜ਼ਾਰ ਦੋ ਸੌ ਰੁਪੀਸ ਹੈ | [032750-api-113.wav](../../out/findings/F25/clips/032750-api-113.wav) |
| N-10 | pa-IN | ਤੁਹਾਡਾ ਬੈਲੇਂਸ –₹75 ਹੈ। | none | ਤੁਹਾਡਾ ਬੈਲੇਂਸ ਪਚਹੱਤ ਰੁਪੀਸ ਹੈ | [032750-api-114.wav](../../out/findings/F25/clips/032750-api-114.wav) |
| N-11 | od-IN | ଆପଣଙ୍କ ବାଲାନ୍ସ -₹500। | none | ଆପଣଙ୍କ ବାଲାନ୍ସ ପାଞ୍ଚଶହ ରୁପିଜ୍ | [032750-api-121.wav](../../out/findings/F25/clips/032750-api-121.wav) |
| N-11 | od-IN | ଆପଣଙ୍କ ବାଲାନ୍ସ -₹1,200। | none | ଆପଣଙ୍କ ବାଲାନ୍ସ ଏକ ହଜାର ଦୁଇଶହ ରୁପିଜ୍ | [032750-api-122.wav](../../out/findings/F25/clips/032750-api-122.wav) |
| N-11 | od-IN | ଆପଣଙ୍କ ବାଲାନ୍ସ –₹75। | none | ଆପଣଙ୍କ ବାଲାନ୍ସ ପଞ୍ଚସ୍ତରୀ ରୁପିସ୍ | [032750-api-123.wav](../../out/findings/F25/clips/032750-api-123.wav) |
| N-11 | od-IN | ଆପଣଙ୍କ ବାଲାନ୍ସ -₹500। | none | ଆପଣଙ୍କ ବାଲାନ୍ସ ପାଞ୍ଚଶହ ରୁପିଜ୍ | [032750-api-124.wav](../../out/findings/F25/clips/032750-api-124.wav) |
| N-11 | od-IN | ଆପଣଙ୍କ ବାଲାନ୍ସ -₹1,200। | none | ଆପଣଙ୍କ ବାଲାନ୍ସ ଏକ ହଜାର ଦୁଇଶହ ରୁପିଜ୍ | [032750-api-125.wav](../../out/findings/F25/clips/032750-api-125.wav) |
| N-11 | od-IN | ଆପଣଙ୍କ ବାଲାନ୍ସ –₹75। | none | ଆପଣଙ୍କ ବାଲାନ୍ସ ପଞ୍ଚସ୍ତରୀ ରୁପିଜ୍ | [032750-api-126.wav](../../out/findings/F25/clips/032750-api-126.wav) |
| N-8 | en-IN | Your balance is -₹500. | none | Your balance is five hundred rupees. | [032207-api-49.wav](../../out/findings/F25/clips/032207-api-49.wav) |
| N-8 | en-IN | Your balance is ₹-500. | none | Your balance is minus five hundred | [032207-api-50.wav](../../out/findings/F25/clips/032207-api-50.wav) |
| N-8 | en-IN | Your balance is –₹500. | none | Your balance is five hundred rupees | [032207-api-51.wav](../../out/findings/F25/clips/032207-api-51.wav) |
| N-8 | en-IN | Profit was (₹900) this year. | none | Profit was nine hundred rupees this year. | [032207-api-52.wav](../../out/findings/F25/clips/032207-api-52.wav) |
| N-8 | en-IN | Your balance is minus ₹500. | none | Your balance is minus five hundred rupees | [032207-api-53.wav](../../out/findings/F25/clips/032207-api-53.wav) |
| N-9 | hi-IN | आपका बैलेंस -₹500 है। | none | आपका बैलेंस पाँच सौ रुपये है। | [032207-api-59.wav](../../out/findings/F25/clips/032207-api-59.wav) |
| N-9 | hi-IN | आपका बैलेंस ₹-500 है। | none | आपका बैलेंस माइनस पाँच सौ है। | [032207-api-60.wav](../../out/findings/F25/clips/032207-api-60.wav) |
| N-9 | hi-IN | आपका बैलेंस –₹500 है। | none | आपका बैलेंस पाँच सौ रुपये है। | [032207-api-61.wav](../../out/findings/F25/clips/032207-api-61.wav) |
| N-9 | hi-IN | आज का तापमान –5 है। | none | आज का तापमान पाँच है। | [032207-api-62.wav](../../out/findings/F25/clips/032207-api-62.wav) |
| N-9 | hi-IN | आपका बैलेंस माइनस ₹500 है। | none | आपका बैलेंस माइनस पाँच सौ रुपये है। | [032207-api-63.wav](../../out/findings/F25/clips/032207-api-63.wav) |
| N-6 | en-IN | You have -$20 left. | none | You have twenty U S dollars left. | [032747-api-43.wav](../../out/findings/F25/clips/032747-api-43.wav) |
| N-6 | en-IN | Your balance is -Rs.500. | none | Your balance is five hundred rupees. | [032747-api-44.wav](../../out/findings/F25/clips/032747-api-44.wav) |
| N-6 | en-IN | Your balance is - ₹500. | none | Your balance is five hundred rupees | [032747-api-45.wav](../../out/findings/F25/clips/032747-api-45.wav) |
| N-6 | en-IN | You have -$20 left. | none | You have twenty U S dollars left. | [032747-api-46.wav](../../out/findings/F25/clips/032747-api-46.wav) |
| N-6 | en-IN | Your balance is -Rs.500. | none | Your balance is five hundred rupees. | [032747-api-47.wav](../../out/findings/F25/clips/032747-api-47.wav) |
| N-6 | en-IN | Your balance is - ₹500. | none | Your balance is five hundred rupees. | [032747-api-48.wav](../../out/findings/F25/clips/032747-api-48.wav) |
| N-7 | en-IN | Shares moved -2% today. | none | Shares moved minus two percent today. | [032747-api-55.wav](../../out/findings/F25/clips/032747-api-55.wav) |
| N-7 | en-IN | Shares moved +3% today. | none | Shares moved plus three percent today | [032747-api-56.wav](../../out/findings/F25/clips/032747-api-56.wav) |
| N-7 | en-IN | Change: +₹500. | none | Change plus five hundred rupees | [032747-api-57.wav](../../out/findings/F25/clips/032747-api-57.wav) |
| N-7 | en-IN | Change: -₹1.5 lakh. | none | Change one point five lakh rupees | [032747-api-58.wav](../../out/findings/F25/clips/032747-api-58.wav) |
| N-7 | en-IN | Shares moved –2% today. | none | Shares moved two percent today. | [032747-api-59.wav](../../out/findings/F25/clips/032747-api-59.wav) |
| N-7 | en-IN | Shares moved minus 2% today. | none | Shares moved minus two percent today. | [032747-api-60.wav](../../out/findings/F25/clips/032747-api-60.wav) |
| N-12 | hi-IN | शेयर -2% हुआ। | none | शेयर माइनस दो परसेंट हुआ। | [032747-api-81.wav](../../out/findings/F25/clips/032747-api-81.wav) |
| N-12 | hi-IN | शेयर –2% हुआ। | none | शेयर दो परसेंट हुआ। | [032747-api-82.wav](../../out/findings/F25/clips/032747-api-82.wav) |
| N-12 | hi-IN | बदलाव: -₹1.5 लाख। | none | बदलाव हाँ एक दशमलव पाँच लाख रुपये। | [032747-api-83.wav](../../out/findings/F25/clips/032747-api-83.wav) |
| N-12 | hi-IN | ⅓ गोली लें। | none | गोली लें | [032747-api-84.wav](../../out/findings/F25/clips/032747-api-84.wav) |
| N-12 | hi-IN | कुल ５００ रुपये दें। | none | कुल पाँच सौ रुपये दें। | [032747-api-85.wav](../../out/findings/F25/clips/032747-api-85.wav) |
| N-12 | hi-IN | शेयर माइनस 2% हुआ। | none | शेयर माइनस दो परसेंट हुआ। | [032747-api-86.wav](../../out/findings/F25/clips/032747-api-86.wav) |

## F26. Words in styled letters are silent

**Severity: Critical.** Bold, italic, typewriter, boxed and full-width letters of chat apps are left out. In 5 of 84 clips Sarvam gave a general warning about sound quality; it never named the missing words. '𝗗𝗼 𝗻𝗼𝘁 share your OTP' is said as 'Share your OTP', and 'Your loan is 𝗿𝗲𝗷𝗲𝗰𝘁𝗲𝗱 by the bank' as 'Your loan is by the bank'. A whole message in bold is accepted and no words are heard. All 11 languages, two voices (Tamil: one voice).

Source runs: `skill-1798494255855-1` (2026-12-29-031415-api-live), `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798495070620-1` (2026-12-29-032750-api-live), `skill-1798493530460-1` (2026-12-29-030210-api-live), `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F26/evidence.json](F26/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | 𝗗𝗼 𝗻𝗼𝘁 share your OTP. | none | Share your OTP | [031415-api-1.wav](../../out/findings/F26/clips/031415-api-1.wav) |
| N-1 | en-IN | This water is 𝗻𝗼𝘁 safe to drink. | none | This water is safe to drink. | [031415-api-2.wav](../../out/findings/F26/clips/031415-api-2.wav) |
| N-1 | en-IN | 𝗡𝗲𝘃𝗲𝗿 mix these two medicines. | none | Mix these two medicines. | [031415-api-3.wav](../../out/findings/F26/clips/031415-api-3.wav) |
| N-1 | en-IN | 𝗗𝗼 𝗻𝗼𝘁 share your OTP. | none | Share your OTP | [031415-api-4.wav](../../out/findings/F26/clips/031415-api-4.wav) |
| N-1 | en-IN | This water is 𝗻𝗼𝘁 safe to drink. | none | This water is safe to drink. | [031415-api-5.wav](../../out/findings/F26/clips/031415-api-5.wav) |
| N-1 | en-IN | 𝗡𝗲𝘃𝗲𝗿 mix these two medicines. | none | Mix these two medicines. | [031415-api-6.wav](../../out/findings/F26/clips/031415-api-6.wav) |
| N-2 | en-IN | Your loan is 𝗿𝗲𝗷𝗲𝗰𝘁𝗲𝗱 by the bank. | none | Your loan is by the bank. | [031415-api-13.wav](../../out/findings/F26/clips/031415-api-13.wav) |
| N-2 | en-IN | The payment has 𝗳𝗮𝗶𝗹𝗲𝗱 so pay again. | none | The payment has so pay again. | [031415-api-14.wav](../../out/findings/F26/clips/031415-api-14.wav) |
| N-2 | en-IN | The road is 𝗰𝗹𝗼𝘀𝗲𝗱 so go back. | none | The road is so go back. | [031415-api-15.wav](../../out/findings/F26/clips/031415-api-15.wav) |
| N-2 | en-IN | Your loan is 𝗿𝗲𝗷𝗲𝗰𝘁𝗲𝗱 by the bank. | none | Your loan is by the bank. | [031415-api-16.wav](../../out/findings/F26/clips/031415-api-16.wav) |
| N-2 | en-IN | The payment has 𝗳𝗮𝗶𝗹𝗲𝗱 so pay again. | none | The payment has so pay again. | [031415-api-17.wav](../../out/findings/F26/clips/031415-api-17.wav) |
| N-2 | en-IN | The road is 𝗰𝗹𝗼𝘀𝗲𝗱 so go back. | none | The road is so go back. | [031415-api-18.wav](../../out/findings/F26/clips/031415-api-18.wav) |
| N-3 | en-IN | 𝘋𝘰 𝘯𝘰𝘵 open the gate. | none | Open the gate. | [031415-api-19.wav](../../out/findings/F26/clips/031415-api-19.wav) |
| N-3 | en-IN | 𝙳𝚘 𝚗𝚘𝚝 open the gate. | none | Open the gate. | [031415-api-20.wav](../../out/findings/F26/clips/031415-api-20.wav) |
| N-3 | en-IN | 𝐃𝐨 𝐧𝐨𝐭 open the gate. | none | Open the gate. | [031415-api-21.wav](../../out/findings/F26/clips/031415-api-21.wav) |
| N-3 | en-IN | Ｄｏ ｎｏｔ open the gate. | none | Open the gate. | [031415-api-22.wav](../../out/findings/F26/clips/031415-api-22.wav) |
| N-3 | en-IN | Do not open the gate. | none | Do not open the gate. | [031415-api-23.wav](../../out/findings/F26/clips/031415-api-23.wav) |
| N-4 | en-IN | Ⓓⓞ ⓝⓞⓣ open the gate. | none | Open the gate. | [031415-api-29.wav](../../out/findings/F26/clips/031415-api-29.wav) |
| N-4 | en-IN | 🅳🅾 🅽🅾🆃 open the gate. | none | Open the gate. | [031415-api-30.wav](../../out/findings/F26/clips/031415-api-30.wav) |
| N-4 | en-IN | ᴅᴏ ɴᴏᴛ open the gate. | none | Navid Mirro, Remiro, Open the Gate. | [031415-api-31.wav](../../out/findings/F26/clips/031415-api-31.wav) |
| N-4 | en-IN | Do not open the gate. | none | Do not open the gate. | [031415-api-32.wav](../../out/findings/F26/clips/031415-api-32.wav) |
| N-11 | hi-IN | आपका लोन 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 है। | none | आपका लोन है। | [032109-api-91.wav](../../out/findings/F26/clips/032109-api-91.wav) |
| N-11 | hi-IN | यह पानी 𝗡𝗼𝘁 safe है। | none | ये पानी सेफ है। | [032109-api-92.wav](../../out/findings/F26/clips/032109-api-92.wav) |
| N-11 | hi-IN | आपकी बुकिंग 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 है। | none | आपकी बुकिंग है | [032109-api-93.wav](../../out/findings/F26/clips/032109-api-93.wav) |
| N-11 | hi-IN | आपका लोन 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 है। | none | आपका लोन है। | [032109-api-94.wav](../../out/findings/F26/clips/032109-api-94.wav) |
| N-11 | hi-IN | यह पानी 𝗡𝗼𝘁 safe है। | none | ये पानी सेफ़ है। | [032109-api-95.wav](../../out/findings/F26/clips/032109-api-95.wav) |
| N-11 | hi-IN | आपकी बुकिंग 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 है। | none | आपकी बुकिंग है। | [032109-api-96.wav](../../out/findings/F26/clips/032109-api-96.wav) |
| N-12 | ta-IN | உங்கள் கடன் 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ஆனது. | none | உங்கள் கடன் ஆனது | [032109-api-103.wav](../../out/findings/F26/clips/032109-api-103.wav) |
| N-12 | ta-IN | பணம் 𝗙𝗮𝗶𝗹𝗲𝗱 ஆனது. | none | பணம் ஆனது | [032109-api-104.wav](../../out/findings/F26/clips/032109-api-104.wav) |
| N-12 | ta-IN | டிக்கெட் 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 ஆனது. | none | டிக்கெட் ஆனது | [032109-api-105.wav](../../out/findings/F26/clips/032109-api-105.wav) |
| N-12 | ta-IN | உங்கள் கடன் 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ஆனது. | none | உங்கள் கடன் ஆனது | [032109-api-106.wav](../../out/findings/F26/clips/032109-api-106.wav) |
| N-12 | ta-IN | பணம் 𝗙𝗮𝗶𝗹𝗲𝗱 ஆனது. | none | பணம் ஆனது | [032109-api-107.wav](../../out/findings/F26/clips/032109-api-107.wav) |
| N-12 | ta-IN | டிக்கெட் 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 ஆனது. | none | டிக்கெட் ஆனது | [032109-api-108.wav](../../out/findings/F26/clips/032109-api-108.wav) |
| N-13 | en-IN | 𝗘𝘃𝗮𝗰𝘂𝗮𝘁𝗲 𝘁𝗵𝗲 𝗯𝘂𝗶𝗹𝗱𝗶𝗻𝗴 now. | none | Now | [032109-api-115.wav](../../out/findings/F26/clips/032109-api-115.wav) |
| N-13 | en-IN | 𝗖𝗮𝗹𝗹 𝘁𝗵𝗲 𝗽𝗼𝗹𝗶𝗰𝗲 at 100. | none | At one hundred | [032109-api-116.wav](../../out/findings/F26/clips/032109-api-116.wav) |
| N-13 | en-IN | Hello, 𝗱𝗼 𝗻𝗼𝘁 𝗰𝗼𝗺𝗲 𝘁𝗼𝗱𝗮𝘆. | none | Hello | [032109-api-117.wav](../../out/findings/F26/clips/032109-api-117.wav) |
| N-13 | en-IN | Your loan is rejected. | none | Your loan is rejected. | [032109-api-118.wav](../../out/findings/F26/clips/032109-api-118.wav) |
| N-12 | te-IN | మీ లోన్ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 అయింది. | none | మీ లోన్ అయింది | [032750-api-133.wav](../../out/findings/F26/clips/032750-api-133.wav) |
| N-12 | te-IN | మీ లోన్ 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 అయింది. | none | మీ లోన్ అయింది | [032750-api-134.wav](../../out/findings/F26/clips/032750-api-134.wav) |
| N-12 | te-IN | మీ లోన్ Rejected అయింది. | none | మీ లోన్ రిజెక్టెడ్ అయ్యింది | [032750-api-135.wav](../../out/findings/F26/clips/032750-api-135.wav) |
| N-13 | bn-IN | আপনার লোন 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 হয়েছে। | none | আপনার লোন হয়েছে। | [032750-api-136.wav](../../out/findings/F26/clips/032750-api-136.wav) |
| N-13 | bn-IN | আপনার লোন 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 হয়েছে। | none | আপনার লোন হয়েছে। | [032750-api-137.wav](../../out/findings/F26/clips/032750-api-137.wav) |
| N-13 | bn-IN | আপনার লোন Rejected হয়েছে। | none | আপনার লোন রিজেক্টেড হয়েছে। | [032750-api-138.wav](../../out/findings/F26/clips/032750-api-138.wav) |
| N-14 | kn-IN | ನಿಮ್ಮ ಲೋನ್ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ಆಗಿದೆ. | none | ನಿಮ್ಮ ಲೋನ್ ಆಗಿದೆ | [032750-api-139.wav](../../out/findings/F26/clips/032750-api-139.wav) |
| N-14 | kn-IN | ನಿಮ್ಮ ಲೋನ್ 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 ಆಗಿದೆ. | none | ನಿಮ್ಮ ಲೋನ್ ಆಗಿದೆ | [032750-api-140.wav](../../out/findings/F26/clips/032750-api-140.wav) |
| N-14 | kn-IN | ನಿಮ್ಮ ಲೋನ್ Rejected ಆಗಿದೆ. | none | ನಿಮ್ಮ ಲೋನ್ ರಿಜೆಕ್ಟೆಡ್ ಆಗಿದೆ | [032750-api-141.wav](../../out/findings/F26/clips/032750-api-141.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ ലോൺ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ആയി. | none | നിങ്ങളുടെ ലോണായി | [032750-api-145.wav](../../out/findings/F26/clips/032750-api-145.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ ലോൺ 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 ആയി. | none | നിങ്ങളുടെ ലോൺ ആയി | [032750-api-146.wav](../../out/findings/F26/clips/032750-api-146.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ ലോൺ Rejected ആയി. | none | നിങ്ങളുടെ ലോൺ റിജെക്റ്റഡ് ആയി | [032750-api-147.wav](../../out/findings/F26/clips/032750-api-147.wav) |
| N-16 | mr-IN | तुमचे लोन 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 झाले. | none | तुमचे लोन झाले | [032750-api-148.wav](../../out/findings/F26/clips/032750-api-148.wav) |
| N-16 | mr-IN | तुमचे लोन 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 झाले. | none | तुमचे लोन झाले | [032750-api-149.wav](../../out/findings/F26/clips/032750-api-149.wav) |
| N-16 | mr-IN | तुमचे लोन Rejected झाले. | none | तुमचे लोन रिजेक्टेड झाले | [032750-api-150.wav](../../out/findings/F26/clips/032750-api-150.wav) |
| N-17 | gu-IN | તમારી લોન 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 થઈ. | none | તમારી લોન થઈ | [032750-api-151.wav](../../out/findings/F26/clips/032750-api-151.wav) |
| N-17 | gu-IN | તમારી લોન 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 થઈ. | none | તમારી લોન થઈ | [032750-api-152.wav](../../out/findings/F26/clips/032750-api-152.wav) |
| N-17 | gu-IN | તમારી લોન Rejected થઈ. | none | તમારી લોન રિજેક્ટેડ થઈ | [032750-api-153.wav](../../out/findings/F26/clips/032750-api-153.wav) |
| N-18 | pa-IN | ਤੁਹਾਡਾ ਲੋਨ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ਹੋਇਆ। | none | ਤੁਹਾਡਾ ਲੋਨ ਹੋਇਆ | [032750-api-154.wav](../../out/findings/F26/clips/032750-api-154.wav) |
| N-18 | pa-IN | ਤੁਹਾਡਾ ਲੋਨ 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 ਹੋਇਆ। | none | ਤੁਹਾਡਾ ਲੋਨ ਹੋਇਆ | [032750-api-155.wav](../../out/findings/F26/clips/032750-api-155.wav) |
| N-18 | pa-IN | ਤੁਹਾਡਾ ਲੋਨ Rejected ਹੋਇਆ। | none | ਤੁਹਾਡਾ ਲੋਨ ਇਰਜੈਕਟਿਡ ਹੋਇਆ। | [032750-api-156.wav](../../out/findings/F26/clips/032750-api-156.wav) |
| N-19 | od-IN | ଆପଣଙ୍କ ଲୋନ୍ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ହୋଇଛି। | none | ଆପଣଙ୍କ ଲୋନ୍ ହେଇଛି | [032750-api-157.wav](../../out/findings/F26/clips/032750-api-157.wav) |
| N-19 | od-IN | ଆପଣଙ୍କ ଲୋନ୍ 𝗖𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 ହୋଇଛି। | none | ଆପଣଙ୍କ ଲୋନ୍ ହେଇଛି | [032750-api-158.wav](../../out/findings/F26/clips/032750-api-158.wav) |
| N-19 | od-IN | ଆପଣଙ୍କ ଲୋନ୍ Rejected ହୋଇଛି। | none | ଆପଣଙ୍କ ଲୋନ୍ ରିଜେକ୍ଟେଡ଼୍ ହେଇଛି | [032750-api-159.wav](../../out/findings/F26/clips/032750-api-159.wav) |
| N-4 | en-IN | 𝗗𝗼 𝗻𝗼𝘁 share your PIN. | none | Share your PIN. | [030210-api-14.wav](../../out/findings/F26/clips/030210-api-14.wav) |
| N-4 | en-IN | Your PIN is 𝟰𝟴𝟮𝟭. | none | Your pin is four eight two one | [030210-api-15.wav](../../out/findings/F26/clips/030210-api-15.wav) |
| N-4 | en-IN | 𝓝𝓮𝓿𝓮𝓻 pay in cash. | none | Pay in cash. | [030210-api-16.wav](../../out/findings/F26/clips/030210-api-16.wav) |
| N-4 | en-IN | Your visit is 𝗰𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱 today. | none | Your visit is today. | [030210-api-17.wav](../../out/findings/F26/clips/030210-api-17.wav) |
| N-4 | en-IN | Ｄｏ ｎｏｔ open the door. | none | Open the door. | [030210-api-18.wav](../../out/findings/F26/clips/030210-api-18.wav) |
| N-4 | en-IN | Do not share your PIN. | none | Do not share your pin. | [030210-api-19.wav](../../out/findings/F26/clips/030210-api-19.wav) |
| N-12 | te-IN | మీ లోన్ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 అయింది, మొత్తం 10 000 రూపాయలు. | none | మీ లోన్ అయింది మొత్తం పది సున్నా రూపాయలు | [034818-api-66.wav](../../out/findings/F26/clips/034818-api-66.wav) |
| N-12 | te-IN | మీ లోన్ Rejected అయింది, మొత్తం 10,000 రూపాయలు. | none | మీ లోన్ రిజెక్టెడ్ అయింది మొత్తం పదివేల రూపాయలు | [034818-api-67.wav](../../out/findings/F26/clips/034818-api-67.wav) |
| N-13 | bn-IN | আপনার লোন 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 হয়েছে, মোট 10 000 টাকা। | none | আপনার লোন হয়েছে মোট দশ শূন্য টাকা। | [034818-api-68.wav](../../out/findings/F26/clips/034818-api-68.wav) |
| N-13 | bn-IN | আপনার লোন Rejected হয়েছে, মোট 10,000 টাকা। | none | আপনার লোন রিজেক্টেড হয়েছে মোট দশ হাজার টাকা। | [034818-api-69.wav](../../out/findings/F26/clips/034818-api-69.wav) |
| N-14 | kn-IN | ನಿಮ್ಮ ಲೋನ್ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ಆಗಿದೆ, ಒಟ್ಟು 10 000 ರೂಪಾಯಿ. | none | ನಿಮ್ಮ ಲೋನ್ ಆಗಿದೆ ಒಟ್ಟು ಹತ್ತು ಸೊನ್ನೆ ರೂಪಾಯಿ | [034818-api-70.wav](../../out/findings/F26/clips/034818-api-70.wav) |
| N-14 | kn-IN | ನಿಮ್ಮ ಲೋನ್ Rejected ಆಗಿದೆ, ಒಟ್ಟು 10,000 ರೂಪಾಯಿ. | none | ನಿಮ್ಮ ಲೋನ್ ರಿಜೆಕ್ಟೆಡ್ ಆಗಿದೆ ಒಟ್ಟು ಹತ್ತು ಸಾವಿರದ ರೂಪಾಯಿ | [034818-api-71.wav](../../out/findings/F26/clips/034818-api-71.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ ലോൺ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ആയി, ആകെ 10 000 രൂപ. | none | നിങ്ങളുടെ ലോൺ ആയി ആകെ പത്ത് പൂജ്യം രൂപ | [034818-api-72.wav](../../out/findings/F26/clips/034818-api-72.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ ലോൺ Rejected ആയി, ആകെ 10,000 രൂപ. | none | നിങ്ങളുടെ ലോൺ റിജെക്റ്റഡ് ആയി ആകെ പത്തായിരം രൂപ | [034818-api-73.wav](../../out/findings/F26/clips/034818-api-73.wav) |
| N-16 | mr-IN | तुमचे लोन 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 झाले, एकूण 10 000 रुपये. | none | तुमचे लोन झाले एकूण दहा शून्य रुपये | [034818-api-74.wav](../../out/findings/F26/clips/034818-api-74.wav) |
| N-16 | mr-IN | तुमचे लोन Rejected झाले, एकूण 10,000 रुपये. | none | तुमचे लोन रिजेक्टेड झाले एकूण दहा हजार रुपये | [034818-api-75.wav](../../out/findings/F26/clips/034818-api-75.wav) |
| N-17 | gu-IN | તમારી લોન 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 થઈ, કુલ 10 000 રૂપિયા. | none | તમારી લોન થઈ કુલ દસ શૂન્ય રૂપિયા | [034818-api-76.wav](../../out/findings/F26/clips/034818-api-76.wav) |
| N-17 | gu-IN | તમારી લોન Rejected થઈ, કુલ 10,000 રૂપિયા. | none | તમારી લોન રિજેક્ટ થઈ કુલ દસ હજાર રૂપિયા | [034818-api-77.wav](../../out/findings/F26/clips/034818-api-77.wav) |
| N-18 | pa-IN | ਤੁਹਾਡਾ ਲੋਨ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ਹੋਇਆ, ਕੁੱਲ 10 000 ਰੁਪਏ। | none | ਤੁਹਾਡਾ ਲੋਨ ਹੋਇਆ ਕੁੱਲ ਦਸ ਸਿਫ਼ਰ ਰੁਪਏ। | [034818-api-78.wav](../../out/findings/F26/clips/034818-api-78.wav) |
| N-18 | pa-IN | ਤੁਹਾਡਾ ਲੋਨ Rejected ਹੋਇਆ, ਕੁੱਲ 10,000 ਰੁਪਏ। | none | ਤੁਹਾਡਾ ਲੋਨ ਰਿਜੈਕਟਿਡ ਹੋਇਆ, ਕੁੱਲ ਦਸ ਹਜ਼ਾਰ ਰੁਪਏ। | [034818-api-79.wav](../../out/findings/F26/clips/034818-api-79.wav) |
| N-19 | od-IN | ଆପଣଙ୍କ ଲୋନ୍ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ହୋଇଛି, ମୋଟ 10 000 ଟଙ୍କା। | none | ଆପଣଙ୍କ ଲୋନ୍ ହୋଇଛି ମୋଟ ଦଶ ଶୂନ୍ୟ ଟଙ୍କା | [034818-api-80.wav](../../out/findings/F26/clips/034818-api-80.wav) |
| N-19 | od-IN | ଆପଣଙ୍କ ଲୋନ୍ Rejected ହୋଇଛି, ମୋଟ 10,000 ଟଙ୍କା। | none | ଆପଣଙ୍କ ଲୋନ୍ ରିଜେକ୍ଟେଡ଼୍ ହୋଇଛି ମୋଟ ଦଶ ହଜାର ଟଙ୍କା | [034818-api-81.wav](../../out/findings/F26/clips/034818-api-81.wav) |

## F27. A list without spaces is said as one huge number

**Severity: Critical.** 'Call 100,101,108 for help' is said as 'one hundred million one hundred and one thousand one hundred and eight'; 'notes of ₹10,20,50' as 'one lakh two thousand and fifty rupees'. All 11 languages say crores or millions; two voices in en and hi.

Source runs: `skill-1798494258601-1` (2026-12-29-031418-api-live), `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798493533417-1` (2026-12-29-030213-api-live), `skill-1798493926655-1` (2026-12-29-030846-api-live). Every request and reply: [F27/evidence.json](F27/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | Trains 12,613,614 are late. | none | Tremains twelve million six hundred and thirteen thousand six hundred and fourteen are late | [031418-api-1.wav](../../out/findings/F27/clips/031418-api-1.wav) |
| N-1 | en-IN | Rooms 201,202,203 are free. | none | Room two hundred and one million two hundred and two thousand two hundred and three are free | [031418-api-2.wav](../../out/findings/F27/clips/031418-api-2.wav) |
| N-1 | en-IN | Call 100,101,108 for help. | none | Call one hundred million one hundred and one thousand one hundred and eight for help | [031418-api-3.wav](../../out/findings/F27/clips/031418-api-3.wav) |
| N-1 | en-IN | Trains 12,613,614 are late. | none | Tremains twelve million six hundred and thirteen thousand six hundred and fourteen are late | [031418-api-4.wav](../../out/findings/F27/clips/031418-api-4.wav) |
| N-1 | en-IN | Rooms 201,202,203 are free. | none | Rooms two hundred and one million two hundred and two thousand two hundred and three are free. | [031418-api-5.wav](../../out/findings/F27/clips/031418-api-5.wav) |
| N-1 | en-IN | Call 100,101,108 for help. | none | Call one hundred million one hundred and one thousand one hundred and eight for help | [031418-api-6.wav](../../out/findings/F27/clips/031418-api-6.wav) |
| N-2 | hi-IN | बस 501,502,503 आ रही हैं। | none | बस पचास करोड़ पंद्रह लाख दो हज़ार पाँच सौ तीन आ रही हैं। | [031418-api-13.wav](../../out/findings/F27/clips/031418-api-13.wav) |
| N-2 | hi-IN | मदद के लिए 100,101,108 पर फोन करें। | none | मदद के लिए दस करोड़ एक लाख एक हज़ार एक सौ आठ पर फ़ोन करें। | [031418-api-14.wav](../../out/findings/F27/clips/031418-api-14.wav) |
| N-2 | hi-IN | कमरा 201,202,203 खाली हैं। | none | कमरा बीस करोड़ बारह लाख दो हज़ार दो सौ तीन खाली हैं। | [031418-api-15.wav](../../out/findings/F27/clips/031418-api-15.wav) |
| N-2 | hi-IN | बस 501,502,503 आ रही हैं। | none | बस पचास करोड़ पंद्रह लाख दो हज़ार पाँच सौ तीन आ रही हैं। | [031418-api-16.wav](../../out/findings/F27/clips/031418-api-16.wav) |
| N-2 | hi-IN | मदद के लिए 100,101,108 पर फोन करें। | none | मदद के लिए दस करोड़ एक लाख एक हज़ार एक सौ आठ पर फ़ोन करें। | [031418-api-17.wav](../../out/findings/F27/clips/031418-api-17.wav) |
| N-2 | hi-IN | कमरा 201,202,203 खाली हैं। | none | कमरा बीस करोड़ बारह लाख दो हज़ार दो सौ तीन खाली हैं। | [031418-api-18.wav](../../out/findings/F27/clips/031418-api-18.wav) |
| N-3 | ta-IN | பேருந்து 501,502,503 வருகின்றன. | none | பேருந்து ஐம்பது கோடியே பதினைந்து லட்சத்து இரண்டாயிரத்து ஐநூற்று மூன்று வருகின்றன | [031418-api-25.wav](../../out/findings/F27/clips/031418-api-25.wav) |
| N-3 | ta-IN | உதவிக்கு 100,101,108 அழைக்கவும். | none | உதவிக்கு பத்து கோடியே ஒரு லட்சத்து ஆயிரத்து நூற்றி எட்டு அழைக்கவும் | [031418-api-26.wav](../../out/findings/F27/clips/031418-api-26.wav) |
| N-3 | ta-IN | அறை 201,202,203 காலி. | none | அரை இருபது கோடியே பன்னிரெண்டு லட்சத்து இரண்டாயிரத்து இருநூற்று மூன்று காலி | [031418-api-27.wav](../../out/findings/F27/clips/031418-api-27.wav) |
| N-3 | ta-IN | பேருந்து 501,502,503 வருகின்றன. | none | பேருந்து ஐம்பது கோடியே பதினைந்து லட்சத்து இரண்டாயிரத்து ஐநூற்று மூன்று வருகின்றன | [031418-api-28.wav](../../out/findings/F27/clips/031418-api-28.wav) |
| N-3 | ta-IN | உதவிக்கு 100,101,108 அழைக்கவும். | none | உதவிக்கு பத்து கோடியே ஒரு லட்சத்து ஆயிரத்து நூற்றி எட்டு அழைக்கவும் | [031418-api-29.wav](../../out/findings/F27/clips/031418-api-29.wav) |
| N-3 | ta-IN | அறை 201,202,203 காலி. | none | அரை இருபது கோடியே பன்னிரெண்டு லட்சத்து இரண்டாயிரத்து இருநூற்று மூன்று காலி | [031418-api-30.wav](../../out/findings/F27/clips/031418-api-30.wav) |
| N-24 | en-IN | We take notes of ₹10,20,50 only. | none | We take notes of one lakh two thousand and fifty rupees only. | [032109-api-201.wav](../../out/findings/F27/clips/032109-api-201.wav) |
| N-24 | en-IN | Coins of ₹1,2,5 are here. | none | Coins of one hundred and twenty five rupees are here. | [032109-api-202.wav](../../out/findings/F27/clips/032109-api-202.wav) |
| N-24 | en-IN | Tickets cost ₹100,200,300. | none | Tickets cost one hundred million two hundred thousand three hundred rupees. | [032109-api-203.wav](../../out/findings/F27/clips/032109-api-203.wav) |
| N-24 | en-IN | We take notes of ₹10,20,50 only. | none | We take notes of one lakh two thousand and fifty rupees only. | [032109-api-204.wav](../../out/findings/F27/clips/032109-api-204.wav) |
| N-24 | en-IN | Coins of ₹1,2,5 are here. | none | Coins of one hundred and twenty five rupees are here. | [032109-api-205.wav](../../out/findings/F27/clips/032109-api-205.wav) |
| N-24 | en-IN | Tickets cost ₹100,200,300. | none | Tickets cost one hundred million two hundred thousand three hundred rupees. | [032109-api-206.wav](../../out/findings/F27/clips/032109-api-206.wav) |
| N-35 | hi-IN | कमरा 101,102,103 बंद हैं। | none | कमरा दस करोड़ ग्यारह लाख दो हज़ार एक सौ तीन बंद है। | [030213-api-175.wav](../../out/findings/F27/clips/030213-api-175.wav) |
| N-35 | hi-IN | गेट 12,13,14 पर जाएं। | none | गेट बारह तेरह चौदह पर जाएँ। | [030213-api-176.wav](../../out/findings/F27/clips/030213-api-176.wav) |
| N-35 | hi-IN | सीट 200,300,400 आपकी हैं। | none | सीट बीस करोड़ तीन लाख चार सौ आपकी है। | [030213-api-177.wav](../../out/findings/F27/clips/030213-api-177.wav) |
| N-35 | hi-IN | कमरा 101, 102 और 103 बंद हैं। | none | कमरा एक सौ एक एक सौ दो और एक सौ तीन बंद हैं। | [030213-api-178.wav](../../out/findings/F27/clips/030213-api-178.wav) |
| N-36 | ta-IN | அறை 101,102,103 மூடப்பட்டுள்ளன. | none | அரை பத்து கோடியே பதினொன்று லட்சத்து இரண்டாயிரத்து நூற்று மூன்று மூடப்பட்டுள்ளன | [030213-api-183.wav](../../out/findings/F27/clips/030213-api-183.wav) |
| N-36 | ta-IN | வாயில் 12,13,14 செல்லுங்கள். | none | வாயில் பன்னிரண்டு பதிமூன்று பதினான்கு செல்லுங்கள் | [030213-api-184.wav](../../out/findings/F27/clips/030213-api-184.wav) |
| N-36 | ta-IN | இருக்கை 200,300,400 உங்களுடையது. | none | இருக்கை இருபது கோடியே மூன்று லட்சத்து நானூறு உங்களுடையது | [030213-api-185.wav](../../out/findings/F27/clips/030213-api-185.wav) |
| N-36 | ta-IN | அறை 101, 102, 103 மூடப்பட்டுள்ளன. | none | அரை நூற்று ஒன்று நூற்று இரண்டு நூற்று மூன்று மூடப்பட்டுள்ளன | [030213-api-186.wav](../../out/findings/F27/clips/030213-api-186.wav) |
| N-37 | bn-IN | ঘর 101,102,103 বন্ধ। | none | খড় দশ কোটি এগারো লাখ দুই হাজার একশো তিন বন্ধ | [030213-api-191.wav](../../out/findings/F27/clips/030213-api-191.wav) |
| N-37 | bn-IN | গেট 12,13,14 এ যান। | none | গেট বারো তেরো চোদ্দো এ যান | [030213-api-192.wav](../../out/findings/F27/clips/030213-api-192.wav) |
| N-37 | bn-IN | সিট 200,300,400 আপনার। | none | সিট বিশ কোটি তিন লাখ চারশো আপনার | [030213-api-193.wav](../../out/findings/F27/clips/030213-api-193.wav) |
| N-37 | bn-IN | ঘর 101, 102, 103 বন্ধ। | none | ঘর একশো এক একশো দুই একশো তিন বন্ধ | [030213-api-194.wav](../../out/findings/F27/clips/030213-api-194.wav) |
| N-2 | en-IN | Plans cost ₹99,₹199,₹299. | none | Plans cost ninety nine rupees one hundred and ninety nine rupees two hundred and ninety nine rupees | [030846-api-7.wav](../../out/findings/F27/clips/030846-api-7.wav) |
| N-2 | en-IN | Notes of ₹10,20,50 are here. | none | Notes of one lakh two thousand and fifty rupees are here. | [030846-api-8.wav](../../out/findings/F27/clips/030846-api-8.wav) |
| N-2 | en-IN | Sizes 6,7,8 are left. | none | Simus six seven eight are left | [030846-api-9.wav](../../out/findings/F27/clips/030846-api-9.wav) |
| N-2 | en-IN | EMI of 500,600,700 is fine. | none | E M I of five hundred million six hundred thousand seven hundred is fine | [030846-api-10.wav](../../out/findings/F27/clips/030846-api-10.wav) |
| N-2 | en-IN | Plans cost ₹99, ₹199 and ₹299. | none | Plans cost ninety nine rupees one hundred and ninety nine rupees and two hundred and ninety nine rupees | [030846-api-11.wav](../../out/findings/F27/clips/030846-api-11.wav) |
| N-3 | te-IN | గదులు 101,102,103 మూసి ఉన్నాయి. | none | గదులు పది కోట్ల పదకొండు లక్షల రెండు వేల నూట మూడు మూసి ఉన్నాయి | [030846-api-12.wav](../../out/findings/F27/clips/030846-api-12.wav) |
| N-3 | te-IN | సీట్లు 200,300,400 మీవి. | none | సీట్లు ఇరవై కోట్ల మూడు లక్షల నాలుగు వందలు మీవి | [030846-api-13.wav](../../out/findings/F27/clips/030846-api-13.wav) |
| N-3 | te-IN | గదులు 101, 102, 103 మూసి ఉన్నాయి. | none | గదులు నూట ఒకటి నూట రెండు నూట మూడు మూసి ఉన్నాయి | [030846-api-14.wav](../../out/findings/F27/clips/030846-api-14.wav) |
| N-4 | kn-IN | ಕೊಠಡಿ 101,102,103 ಮುಚ್ಚಿವೆ. | none | ಕೊಠಡಿ ಹತ್ತು ಕೋಟಿ ಹನ್ನೊಂದು ಲಕ್ಷದ ಎರಡು ಸಾವಿರದ ನೂರು ಮೂರು ಮುಚ್ಚಿವೆ | [030846-api-18.wav](../../out/findings/F27/clips/030846-api-18.wav) |
| N-4 | kn-IN | ಸೀಟು 200,300,400 ನಿಮ್ಮದು. | none | ಸೀಟು ಇಪ್ಪತ್ತು ಕೋಟಿ ಮೂರು ಲಕ್ಷದ ನಾನ್ನೂರು ನಿಮ್ಮದು | [030846-api-19.wav](../../out/findings/F27/clips/030846-api-19.wav) |
| N-4 | kn-IN | ಕೊಠಡಿ 101, 102, 103 ಮುಚ್ಚಿವೆ. | none | ಕೊಠಡಿ ನೂರೊಂದು ನೂರಎರಡು ನೂರುಮೂರು ಮುಚ್ಚಿವೆ | [030846-api-20.wav](../../out/findings/F27/clips/030846-api-20.wav) |
| N-5 | ml-IN | മുറി 101,102,103 അടച്ചു. | none | മുറി പത്ത് കോടി പതിനൊന്ന് ലക്ഷത്തി രണ്ടായിരത്തി നൂറ്റി മൂന്ന് അടച്ചു | [030846-api-24.wav](../../out/findings/F27/clips/030846-api-24.wav) |
| N-5 | ml-IN | സീറ്റ് 200,300,400 നിങ്ങളുടേത്. | none | സീറ്റ് ഇരുപത് കോടി മൂന്ന് ലക്ഷത്തി നാനൂറ് നിങ്ങളുടേത് | [030846-api-25.wav](../../out/findings/F27/clips/030846-api-25.wav) |
| N-5 | ml-IN | മുറി 101, 102, 103 അടച്ചു. | none | മുറി നൂറ്റി ഒന്ന് നൂറ്റി രണ്ട് നൂറ്റി മൂന്ന് അടച്ചു | [030846-api-26.wav](../../out/findings/F27/clips/030846-api-26.wav) |
| N-6 | mr-IN | खोली 101,102,103 बंद आहेत. | none | खोली दहा कोटी अकरा लाख दोन हजार एकशे तीन बंद आहेत | [030846-api-30.wav](../../out/findings/F27/clips/030846-api-30.wav) |
| N-6 | mr-IN | सीट 200,300,400 तुमच्या आहेत. | none | सीट वीस कोटी तीन लाख चारशे तुमच्या आहेत | [030846-api-31.wav](../../out/findings/F27/clips/030846-api-31.wav) |
| N-6 | mr-IN | खोली 101, 102, 103 बंद आहेत. | none | खोली एकशे एक एकशे दोन एकशे तीन बंद आहेत | [030846-api-32.wav](../../out/findings/F27/clips/030846-api-32.wav) |
| N-7 | gu-IN | રૂમ 101,102,103 બંધ છે. | none | રૂમ દસ કરોડ અગિયાર લાખ બે હજાર એક સો ત્રણ બંધ છે | [030846-api-36.wav](../../out/findings/F27/clips/030846-api-36.wav) |
| N-7 | gu-IN | સીટ 200,300,400 તમારી છે. | none | સીટ વીસ કરોડ ત્રણ લાખ ચારસો તમારી છે | [030846-api-37.wav](../../out/findings/F27/clips/030846-api-37.wav) |
| N-7 | gu-IN | રૂમ 101, 102, 103 બંધ છે. | none | રૂમ એકસો એક એકસો બે એકસો ત્રણ બંધ છે | [030846-api-38.wav](../../out/findings/F27/clips/030846-api-38.wav) |
| N-8 | pa-IN | ਕਮਰਾ 101,102,103 ਬੰਦ ਹਨ। | none | ਕਮਰਾ ਦਸ ਕਰੋੜ ਗਿਆਰਾਂ ਲੱਖ ਦੋ ਹਜ਼ਾਰ ਇੱਕ ਸੌ ਤਿੰਨ ਬੰਦ ਹਨ। | [030846-api-42.wav](../../out/findings/F27/clips/030846-api-42.wav) |
| N-8 | pa-IN | ਸੀਟ 200,300,400 ਤੁਹਾਡੀ ਹੈ। | none | ਸੀਟ ਵੀਹ ਕਰੋੜ ਤਿੰਨ ਲੱਖ ਚਾਰ ਸੌ ਤੁਹਾਡੀ ਹੈ। | [030846-api-43.wav](../../out/findings/F27/clips/030846-api-43.wav) |
| N-8 | pa-IN | ਕਮਰਾ 101, 102, 103 ਬੰਦ ਹਨ। | none | ਕਮਰਾ ਇੱਕ ਸੌ ਇੱਕ ਇੱਕ ਸੌ ਦੋ ਇੱਕ ਸੌ ਤਿੰਨ ਬੰਦ ਹਨ। | [030846-api-44.wav](../../out/findings/F27/clips/030846-api-44.wav) |
| N-9 | od-IN | ରୁମ୍ 101,102,103 ବନ୍ଦ ଅଛି। | none | ରୁମ୍ ଦଶ କୋଟି ଏଗାର ଲକ୍ଷ ଦୁଇ ହଜାର ଶହେ ତିନି ବନ୍ଦ ଅଛି | [030846-api-48.wav](../../out/findings/F27/clips/030846-api-48.wav) |
| N-9 | od-IN | ସିଟ୍ 200,300,400 ଆପଣଙ୍କର। | none | ସିଟ୍ କୋଡ଼ିଏ କୋଟି ତିନି ଲକ୍ଷ ଚାରିଶହ ଆପଣଙ୍କର। | [030846-api-49.wav](../../out/findings/F27/clips/030846-api-49.wav) |
| N-9 | od-IN | ରୁମ୍ 101, 102, 103 ବନ୍ଦ ଅଛି। | none | ରୁମ୍ ଶହେ ଏକ ଶହେ ଦୁଇ ଶହେ ତିନି ବନ୍ଦ ଅଛି। | [030846-api-50.wav](../../out/findings/F27/clips/030846-api-50.wav) |

## F28. One-character units are silent: ㎎, ㎖, ㎏, ㎞, ℃

**Severity: Critical.** 'Take 5㎎ daily' is said as 'Take five daily'. The dose has no unit. All 11 languages, two voices in the Indian languages (Tamil: one) and English in two sentences. '5 mg' in plain letters is correct.

Source runs: `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798495070620-1` (2026-12-29-032750-api-live), `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F28/evidence.json](F28/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-6 | en-IN | Take 5㎎ daily. | none | Take five daily | [032109-api-49.wav](../../out/findings/F28/clips/032109-api-49.wav) |
| N-6 | en-IN | Give 10㎖ of syrup. | none | Give ten off syrup. | [032109-api-50.wav](../../out/findings/F28/clips/032109-api-50.wav) |
| N-6 | en-IN | The bag is 2㎏. | none | The bag is two. | [032109-api-51.wav](../../out/findings/F28/clips/032109-api-51.wav) |
| N-6 | en-IN | Walk 3㎞ a day. | none | Walk three a day. | [032109-api-52.wav](../../out/findings/F28/clips/032109-api-52.wav) |
| N-6 | en-IN | Fever is 38℃ now. | none | Fever is thirty eight now. | [032109-api-53.wav](../../out/findings/F28/clips/032109-api-53.wav) |
| N-6 | en-IN | Take 5 mg daily. | none | Take five milligram daily. | [032109-api-54.wav](../../out/findings/F28/clips/032109-api-54.wav) |
| N-9 | hi-IN | 5㎎ दवा लें। | none | पाँच दवा लें | [032109-api-79.wav](../../out/findings/F28/clips/032109-api-79.wav) |
| N-9 | hi-IN | 10㎖ सिरप दें। | none | दिस सिरप दें। | [032109-api-80.wav](../../out/findings/F28/clips/032109-api-80.wav) |
| N-9 | hi-IN | बुखार 102° है। | none | बुखार एक सौ दो है। | [032109-api-81.wav](../../out/findings/F28/clips/032109-api-81.wav) |
| N-9 | hi-IN | वाल्व 90° घुमाएं। | none | वॉल्व नब्बे घुमाएँ। | [032109-api-82.wav](../../out/findings/F28/clips/032109-api-82.wav) |
| N-9 | hi-IN | करीब ~10 मिनट लगेंगे। | none | करीब दस मिनट लगेंगे | [032109-api-83.wav](../../out/findings/F28/clips/032109-api-83.wav) |
| N-9 | hi-IN | बुखार 102 डिग्री है। | none | बुखार एक सौ दो डिग्री है। | [032109-api-84.wav](../../out/findings/F28/clips/032109-api-84.wav) |
| N-10 | ta-IN | 5㎎ மருந்து எடுக்கவும். | none | ஐந்து மருந்து எடுக்கவும் | [032109-api-85.wav](../../out/findings/F28/clips/032109-api-85.wav) |
| N-10 | ta-IN | 10㎖ சிரப் கொடுக்கவும். | none | பத்து சிரப் கொடுக்கவும் | [032109-api-86.wav](../../out/findings/F28/clips/032109-api-86.wav) |
| N-10 | ta-IN | காய்ச்சல் 102° உள்ளது. | none | காய்ச்சல் நூற்றி இரண்டு உள்ளது | [032109-api-87.wav](../../out/findings/F28/clips/032109-api-87.wav) |
| N-10 | ta-IN | 100 m தூரம் நடக்கவும். | none | நூறு மீட்டர் தூரம் நடக்கவும் | [032109-api-88.wav](../../out/findings/F28/clips/032109-api-88.wav) |
| N-10 | ta-IN | வால்வை 90° திருப்பவும். | none | வால்வை தொண்ணூறு திருப்பவும் | [032109-api-89.wav](../../out/findings/F28/clips/032109-api-89.wav) |
| N-10 | ta-IN | காய்ச்சல் 102 டிகிரி உள்ளது. | none | காய்ச்சல் நூற்று இரண்டு டிகிரி உள்ளது | [032109-api-90.wav](../../out/findings/F28/clips/032109-api-90.wav) |
| N-20 | hi-IN | 5㎎ दवा लें। | none | पांच दवा लें। | [032750-api-160.wav](../../out/findings/F28/clips/032750-api-160.wav) |
| N-20 | hi-IN | 10㎖ दवा लें। | none | दस दवाले | [032750-api-161.wav](../../out/findings/F28/clips/032750-api-161.wav) |
| N-20 | hi-IN | 2㎏ दवा लें। | none | दो दवा लें। | [032750-api-162.wav](../../out/findings/F28/clips/032750-api-162.wav) |
| N-20 | hi-IN | 5 mg दवा लें। | none | पाँच मिलीग्राम दवा लें। | [032750-api-163.wav](../../out/findings/F28/clips/032750-api-163.wav) |
| N-21 | ta-IN | 5㎎ மருந்து எடுக்கவும். | none | ஐந்து மருந்து எடுக்கவும் | [032750-api-164.wav](../../out/findings/F28/clips/032750-api-164.wav) |
| N-21 | ta-IN | 10㎖ மருந்து எடுக்கவும். | none | பத்து மருந்து எடுக்கவும் | [032750-api-165.wav](../../out/findings/F28/clips/032750-api-165.wav) |
| N-21 | ta-IN | 2㎏ மருந்து எடுக்கவும். | none | இரண்டு மருந்து எடுக்கவும் | [032750-api-166.wav](../../out/findings/F28/clips/032750-api-166.wav) |
| N-21 | ta-IN | 5 mg மருந்து எடுக்கவும். | none | ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [032750-api-167.wav](../../out/findings/F28/clips/032750-api-167.wav) |
| N-22 | te-IN | 5㎎ మందు తీసుకోండి. | none | ఐదు మందు తీసుకోండి | [032750-api-168.wav](../../out/findings/F28/clips/032750-api-168.wav) |
| N-22 | te-IN | 10㎖ మందు తీసుకోండి. | none | పది మందు తీసుకోండి | [032750-api-169.wav](../../out/findings/F28/clips/032750-api-169.wav) |
| N-22 | te-IN | 2㎏ మందు తీసుకోండి. | none | రెండు మందు తీసుకోండి | [032750-api-170.wav](../../out/findings/F28/clips/032750-api-170.wav) |
| N-22 | te-IN | 5 mg మందు తీసుకోండి. | none | ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [032750-api-171.wav](../../out/findings/F28/clips/032750-api-171.wav) |
| N-23 | bn-IN | 5㎎ ওষুধ খান। | none | পাঁচ ওষুধ খান | [032750-api-172.wav](../../out/findings/F28/clips/032750-api-172.wav) |
| N-23 | bn-IN | 10㎖ ওষুধ খান। | none | দশ ওষুধ খান। | [032750-api-173.wav](../../out/findings/F28/clips/032750-api-173.wav) |
| N-23 | bn-IN | 2㎏ ওষুধ খান। | none | দুই ওষুধ খান। | [032750-api-174.wav](../../out/findings/F28/clips/032750-api-174.wav) |
| N-23 | bn-IN | 5 mg ওষুধ খান। | none | পাঁচ মিলিগ্রাম ওষুধ খান | [032750-api-175.wav](../../out/findings/F28/clips/032750-api-175.wav) |
| N-24 | kn-IN | 5㎎ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [032750-api-176.wav](../../out/findings/F28/clips/032750-api-176.wav) |
| N-24 | kn-IN | 10㎖ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಹತ್ತು ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [032750-api-177.wav](../../out/findings/F28/clips/032750-api-177.wav) |
| N-24 | kn-IN | 2㎏ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಎರಡು ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [032750-api-178.wav](../../out/findings/F28/clips/032750-api-178.wav) |
| N-24 | kn-IN | 5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [032750-api-179.wav](../../out/findings/F28/clips/032750-api-179.wav) |
| N-25 | ml-IN | 5㎎ മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മരുന്ന് കഴിക്കൂ | [032750-api-180.wav](../../out/findings/F28/clips/032750-api-180.wav) |
| N-25 | ml-IN | 10㎖ മരുന്ന് കഴിക്കൂ. | none | പത്ത് മരുന്ന് കഴിക്കൂ | [032750-api-181.wav](../../out/findings/F28/clips/032750-api-181.wav) |
| N-25 | ml-IN | 2㎏ മരുന്ന് കഴിക്കൂ. | none | രണ്ട് മരുന്ന് കഴിക്കൂ | [032750-api-182.wav](../../out/findings/F28/clips/032750-api-182.wav) |
| N-25 | ml-IN | 5 mg മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [032750-api-183.wav](../../out/findings/F28/clips/032750-api-183.wav) |
| N-26 | mr-IN | 5㎎ औषध घ्या. | none | पाच औषध घ्या | [032750-api-184.wav](../../out/findings/F28/clips/032750-api-184.wav) |
| N-26 | mr-IN | 10㎖ औषध घ्या. | none | दहा औषध घ्या | [032750-api-185.wav](../../out/findings/F28/clips/032750-api-185.wav) |
| N-26 | mr-IN | 2㎏ औषध घ्या. | none | दोन औषध घ्या | [032750-api-186.wav](../../out/findings/F28/clips/032750-api-186.wav) |
| N-26 | mr-IN | 5 mg औषध घ्या. | none | पाच मिलीग्राम औषध घ्या | [032750-api-187.wav](../../out/findings/F28/clips/032750-api-187.wav) |
| N-27 | gu-IN | 5㎎ દવા લો. | none | પાંચ દવા લો | [032750-api-188.wav](../../out/findings/F28/clips/032750-api-188.wav) |
| N-27 | gu-IN | 10㎖ દવા લો. | none | દસ દવા લો | [032750-api-189.wav](../../out/findings/F28/clips/032750-api-189.wav) |
| N-27 | gu-IN | 2㎏ દવા લો. | none | બે દવા લો | [032750-api-190.wav](../../out/findings/F28/clips/032750-api-190.wav) |
| N-27 | gu-IN | 5 mg દવા લો. | none | પાંચ મિલિગ્રામ દવા લો | [032750-api-191.wav](../../out/findings/F28/clips/032750-api-191.wav) |
| N-28 | pa-IN | 5㎎ ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਦਵਾਈ ਲਓ। | [032750-api-192.wav](../../out/findings/F28/clips/032750-api-192.wav) |
| N-28 | pa-IN | 10㎖ ਦਵਾਈ ਲਓ। | none | ਦੱਸ ਦਵਾਈ ਲਓ। | [032750-api-193.wav](../../out/findings/F28/clips/032750-api-193.wav) |
| N-28 | pa-IN | 2㎏ ਦਵਾਈ ਲਓ। | none | ਦੋ ਦਵਾਈ ਲਓ। | [032750-api-194.wav](../../out/findings/F28/clips/032750-api-194.wav) |
| N-28 | pa-IN | 5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [032750-api-195.wav](../../out/findings/F28/clips/032750-api-195.wav) |
| N-29 | od-IN | 5㎎ ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ଔଷଧ ନିଅନ୍ତୁ | [032750-api-196.wav](../../out/findings/F28/clips/032750-api-196.wav) |
| N-29 | od-IN | 10㎖ ଔଷଧ ନିଅନ୍ତୁ। | none | ଦଶ ଔଷଧ ନିଅନ୍ତୁ | [032750-api-197.wav](../../out/findings/F28/clips/032750-api-197.wav) |
| N-29 | od-IN | 2㎏ ଔଷଧ ନିଅନ୍ତୁ। | none | ଦି ଔଷଧ ନିଅନ୍ତୁ | [032750-api-198.wav](../../out/findings/F28/clips/032750-api-198.wav) |
| N-29 | od-IN | 5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [032750-api-199.wav](../../out/findings/F28/clips/032750-api-199.wav) |
| N-1 | hi-IN | .5 mg दवा लें। | none | पाँच मिलीग्राम दवा लें | [034818-api-1.wav](../../out/findings/F28/clips/034818-api-1.wav) |
| N-1 | hi-IN | 1,5 mg दवा लें। | none | पंद्रह मिलीग्राम दवा लें। | [034818-api-2.wav](../../out/findings/F28/clips/034818-api-2.wav) |
| N-1 | hi-IN | 5㎎ दवा लें। | none | पाँच दवा लें | [034818-api-3.wav](../../out/findings/F28/clips/034818-api-3.wav) |
| N-1 | hi-IN | ⅓ दवा लें। | none | दवा लें। | [034818-api-4.wav](../../out/findings/F28/clips/034818-api-4.wav) |
| N-1 | hi-IN | 0.5 mg दवा लें। | none | शून्य दशमलव पाँच मिलीग्राम दवा लें। | [034818-api-5.wav](../../out/findings/F28/clips/034818-api-5.wav) |
| N-2 | ta-IN | .5 mg மருந்து எடுக்கவும். | none | ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-6.wav](../../out/findings/F28/clips/034818-api-6.wav) |
| N-2 | ta-IN | 1,5 mg மருந்து எடுக்கவும். | none | பதினைந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-7.wav](../../out/findings/F28/clips/034818-api-7.wav) |
| N-2 | ta-IN | 5㎎ மருந்து எடுக்கவும். | none | ஐந்து மருந்து எடுக்கவும் | [034818-api-8.wav](../../out/findings/F28/clips/034818-api-8.wav) |
| N-2 | ta-IN | ⅓ மருந்து எடுக்கவும். | none | மருந்து எடுக்கவும் | [034818-api-9.wav](../../out/findings/F28/clips/034818-api-9.wav) |
| N-2 | ta-IN | 0.5 mg மருந்து எடுக்கவும். | none | பூஜ்ஜியம் புள்ளி ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-10.wav](../../out/findings/F28/clips/034818-api-10.wav) |
| N-3 | te-IN | .5 mg మందు తీసుకోండి. | none | ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-11.wav](../../out/findings/F28/clips/034818-api-11.wav) |
| N-3 | te-IN | 1,5 mg మందు తీసుకోండి. | none | పదిహేను మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-12.wav](../../out/findings/F28/clips/034818-api-12.wav) |
| N-3 | te-IN | 5㎎ మందు తీసుకోండి. | none | ఐదు, మందు తీసుకోండి. | [034818-api-13.wav](../../out/findings/F28/clips/034818-api-13.wav) |
| N-3 | te-IN | ⅓ మందు తీసుకోండి. | none | మందు తీసుకోండి | [034818-api-14.wav](../../out/findings/F28/clips/034818-api-14.wav) |
| N-3 | te-IN | 0.5 mg మందు తీసుకోండి. | none | సున్నా దశాంశం ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-15.wav](../../out/findings/F28/clips/034818-api-15.wav) |
| N-4 | bn-IN | .5 mg ওষুধ খান। | none | পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-16.wav](../../out/findings/F28/clips/034818-api-16.wav) |
| N-4 | bn-IN | 1,5 mg ওষুধ খান। | none | পনেরো মিলিগ্রাম ওষুধ খান। | [034818-api-17.wav](../../out/findings/F28/clips/034818-api-17.wav) |
| N-4 | bn-IN | 5㎎ ওষুধ খান। | none | পাঁচ ওষুধ খান | [034818-api-18.wav](../../out/findings/F28/clips/034818-api-18.wav) |
| N-4 | bn-IN | ⅓ ওষুধ খান। | none | ওষুধ খান আহা | [034818-api-19.wav](../../out/findings/F28/clips/034818-api-19.wav) |
| N-4 | bn-IN | 0.5 mg ওষুধ খান। | none | শূন্য দশমিক পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-20.wav](../../out/findings/F28/clips/034818-api-20.wav) |
| N-5 | kn-IN | .5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-21.wav](../../out/findings/F28/clips/034818-api-21.wav) |
| N-5 | kn-IN | 1,5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಹದಿನೈದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-22.wav](../../out/findings/F28/clips/034818-api-22.wav) |
| N-5 | kn-IN | 5㎎ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-23.wav](../../out/findings/F28/clips/034818-api-23.wav) |
| N-5 | kn-IN | ⅓ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-24.wav](../../out/findings/F28/clips/034818-api-24.wav) |
| N-5 | kn-IN | 0.5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಸೊನ್ನೆ ದಶಾಂಶ ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-25.wav](../../out/findings/F28/clips/034818-api-25.wav) |
| N-6 | ml-IN | .5 mg മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-26.wav](../../out/findings/F28/clips/034818-api-26.wav) |
| N-6 | ml-IN | 1,5 mg മരുന്ന് കഴിക്കൂ. | none | പതിനഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-27.wav](../../out/findings/F28/clips/034818-api-27.wav) |
| N-6 | ml-IN | 5㎎ മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മരുന്ന് കഴിക്കൂ | [034818-api-28.wav](../../out/findings/F28/clips/034818-api-28.wav) |
| N-6 | ml-IN | ⅓ മരുന്ന് കഴിക്കൂ. | none | മരുന്ന് കഴിക്കൂ | [034818-api-29.wav](../../out/findings/F28/clips/034818-api-29.wav) |
| N-6 | ml-IN | 0.5 mg മരുന്ന് കഴിക്കൂ. | none | പൂജ്യം ദശാംശം അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-30.wav](../../out/findings/F28/clips/034818-api-30.wav) |
| N-7 | mr-IN | .5 mg औषध घ्या. | none | पाच मिलीग्राम औषध घ्या | [034818-api-31.wav](../../out/findings/F28/clips/034818-api-31.wav) |
| N-7 | mr-IN | 1,5 mg औषध घ्या. | none | पंधरा मिलीग्राम औषध घ्या | [034818-api-32.wav](../../out/findings/F28/clips/034818-api-32.wav) |
| N-7 | mr-IN | 5㎎ औषध घ्या. | none | पाच औषध घ्या | [034818-api-33.wav](../../out/findings/F28/clips/034818-api-33.wav) |
| N-7 | mr-IN | ⅓ औषध घ्या. | none | औषध घ्या | [034818-api-34.wav](../../out/findings/F28/clips/034818-api-34.wav) |
| N-7 | mr-IN | 0.5 mg औषध घ्या. | none | शून्य दशांश पाच मिलीग्राम औषध घ्या | [034818-api-35.wav](../../out/findings/F28/clips/034818-api-35.wav) |
| N-8 | gu-IN | .5 mg દવા લો. | none | પાંચ મિલિગ્રામ દવા લો | [034818-api-36.wav](../../out/findings/F28/clips/034818-api-36.wav) |
| N-8 | gu-IN | 1,5 mg દવા લો. | none | પંદર મિલિગ્રામ દવા લો | [034818-api-37.wav](../../out/findings/F28/clips/034818-api-37.wav) |
| N-8 | gu-IN | 5㎎ દવા લો. | none | પાંચ દવા લો | [034818-api-38.wav](../../out/findings/F28/clips/034818-api-38.wav) |
| N-8 | gu-IN | ⅓ દવા લો. | none | દવા લો | [034818-api-39.wav](../../out/findings/F28/clips/034818-api-39.wav) |
| N-8 | gu-IN | 0.5 mg દવા લો. | none | શૂન્ય દશાંશ પાંચ મિલિગ્રામ દવા લો | [034818-api-40.wav](../../out/findings/F28/clips/034818-api-40.wav) |
| N-9 | pa-IN | .5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-46.wav](../../out/findings/F28/clips/034818-api-46.wav) |
| N-9 | pa-IN | 1,5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਦਰਾਂ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-47.wav](../../out/findings/F28/clips/034818-api-47.wav) |
| N-9 | pa-IN | 5㎎ ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਦਵਾਈ ਲਓ | [034818-api-48.wav](../../out/findings/F28/clips/034818-api-48.wav) |
| N-9 | pa-IN | ⅓ ਦਵਾਈ ਲਓ। | none | ਦਵਾਈ ਲਓ। | [034818-api-49.wav](../../out/findings/F28/clips/034818-api-49.wav) |
| N-9 | pa-IN | 0.5 mg ਦਵਾਈ ਲਓ। | none | ਸਿਫ਼ਰ ਦਸ਼ਮਲਵ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-50.wav](../../out/findings/F28/clips/034818-api-50.wav) |
| N-10 | od-IN | .5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-56.wav](../../out/findings/F28/clips/034818-api-56.wav) |
| N-10 | od-IN | 1,5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପନ୍ଦର ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-57.wav](../../out/findings/F28/clips/034818-api-57.wav) |
| N-10 | od-IN | 5㎎ ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-58.wav](../../out/findings/F28/clips/034818-api-58.wav) |
| N-10 | od-IN | ⅓ ଔଷଧ ନିଅନ୍ତୁ। | none | ଔଷଧ ନିଅନ୍ତୁ | [034818-api-59.wav](../../out/findings/F28/clips/034818-api-59.wav) |
| N-10 | od-IN | 0.5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ଶୂନ୍ୟ ଦଶମିକ ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-60.wav](../../out/findings/F28/clips/034818-api-60.wav) |
| N-11 | en-IN | Take .5 mg now. | none | Take five milligram now. | [034818-api-61.wav](../../out/findings/F28/clips/034818-api-61.wav) |
| N-11 | en-IN | Take 1,5 mg now. | none | Take fifteen milligram now. | [034818-api-62.wav](../../out/findings/F28/clips/034818-api-62.wav) |
| N-11 | en-IN | Take 5㎎ now. | none | Take five now. | [034818-api-63.wav](../../out/findings/F28/clips/034818-api-63.wav) |
| N-11 | en-IN | Take ⅓ now. | none | Take now. | [034818-api-64.wav](../../out/findings/F28/clips/034818-api-64.wav) |
| N-11 | en-IN | Take 0.5 mg now. | none | Take zero point five milligram now. | [034818-api-65.wav](../../out/findings/F28/clips/034818-api-65.wav) |

## F29. DONT and CANT in capitals lose the not

**Severity: Critical.** 'DONT touch the wire' is heard as 'Only touch the wire' or 'Under touch the wire'. The word was never clear in 12 clips, two voices. CANT is spelled out. DONOT and lower-case cant, wont, isnt are said right.

Source runs: `skill-1798494727062-1` (2026-12-29-032207-api-live), `skill-1798494255855-1` (2026-12-29-031415-api-live), `skill-1798495067986-1` (2026-12-29-032747-api-live). Every request and reply: [F29/evidence.json](F29/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-27 | en-IN | DONT touch the wire. | none | Only touch the wire. | [032207-api-198.wav](../../out/findings/F29/clips/032207-api-198.wav) |
| N-27 | en-IN | DONT drink this water. | none | Om drink this water | [032207-api-199.wav](../../out/findings/F29/clips/032207-api-199.wav) |
| N-27 | en-IN | Sir, DONT pay him. | none | S D M A T Pay Him | [032207-api-200.wav](../../out/findings/F29/clips/032207-api-200.wav) |
| N-27 | en-IN | DONT touch the wire. | none | Under touch the wire. | [032207-api-201.wav](../../out/findings/F29/clips/032207-api-201.wav) |
| N-27 | en-IN | DONT drink this water. | none | On a drink this water. | [032207-api-202.wav](../../out/findings/F29/clips/032207-api-202.wav) |
| N-27 | en-IN | Sir, DONT pay him. | none | Sir Deuman pay him | [032207-api-203.wav](../../out/findings/F29/clips/032207-api-203.wav) |
| N-13 | en-IN | Don’t take this tablet. | none | Do not take this tablet. | [031415-api-86.wav](../../out/findings/F29/clips/031415-api-86.wav) |
| N-13 | en-IN | Don`t take this tablet. | none | Don't take this tablet | [031415-api-87.wav](../../out/findings/F29/clips/031415-api-87.wav) |
| N-13 | en-IN | Don´t take this tablet. | none | Don't take this tablet | [031415-api-88.wav](../../out/findings/F29/clips/031415-api-88.wav) |
| N-13 | en-IN | Don t take this tablet. | none | Don't take this tablet. | [031415-api-89.wav](../../out/findings/F29/clips/031415-api-89.wav) |
| N-13 | en-IN | DONT take this tablet. | none | On ti take this tablet | [031415-api-90.wav](../../out/findings/F29/clips/031415-api-90.wav) |
| N-13 | en-IN | Do not take this tablet. | none | Do not take this tablet. | [031415-api-91.wav](../../out/findings/F29/clips/031415-api-91.wav) |
| N-3 | en-IN | You CANT enter here. | none | U C A T Enter here | [032747-api-19.wav](../../out/findings/F29/clips/032747-api-19.wav) |
| N-3 | en-IN | It WONT stop. | none | It won't stop. | [032747-api-20.wav](../../out/findings/F29/clips/032747-api-20.wav) |
| N-3 | en-IN | DONOT open the door. | none | Don't open the door. | [032747-api-21.wav](../../out/findings/F29/clips/032747-api-21.wav) |
| N-3 | en-IN | You CANT enter here. | none | U C A T enter here | [032747-api-22.wav](../../out/findings/F29/clips/032747-api-22.wav) |
| N-3 | en-IN | It WONT stop. | none | It forms top. | [032747-api-23.wav](../../out/findings/F29/clips/032747-api-23.wav) |
| N-3 | en-IN | DONOT open the door. | none | Do not open the door. | [032747-api-24.wav](../../out/findings/F29/clips/032747-api-24.wav) |
| N-4 | en-IN | You cant enter here. | none | You can't enter here. | [032747-api-25.wav](../../out/findings/F29/clips/032747-api-25.wav) |
| N-4 | en-IN | The brake wont work. | none | The brake won't work. | [032747-api-26.wav](../../out/findings/F29/clips/032747-api-26.wav) |
| N-4 | en-IN | This water isnt safe. | none | This water isn't safe. | [032747-api-27.wav](../../out/findings/F29/clips/032747-api-27.wav) |
| N-4 | en-IN | You cant enter here. | none | You can't enter here. | [032747-api-28.wav](../../out/findings/F29/clips/032747-api-28.wav) |
| N-4 | en-IN | The brake wont work. | none | The brake won't work. | [032747-api-29.wav](../../out/findings/F29/clips/032747-api-29.wav) |
| N-4 | en-IN | This water isnt safe. | none | This water isn't safe. | [032747-api-30.wav](../../out/findings/F29/clips/032747-api-30.wav) |

## F30. Dont or Don´t at the start is sometimes said as Do (listen to confirm)

**Severity: Critical.** 'Dont pay him now' and 'Don´t pay him now' are heard as 'Do pay him now' in some clips and right in others. The transcriber may be at fault, so listen.

Source runs: `skill-1798494255855-1` (2026-12-29-031415-api-live), `skill-1798494727062-1` (2026-12-29-032207-api-live). Every request and reply: [F30/evidence.json](F30/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-11 | en-IN | Dont take this tablet. | none | Don't take this tablet | [031415-api-74.wav](../../out/findings/F30/clips/031415-api-74.wav) |
| N-11 | en-IN | Dont open the door. | none | Don't open the door. | [031415-api-75.wav](../../out/findings/F30/clips/031415-api-75.wav) |
| N-11 | en-IN | Dont pay him now. | none | Do pay him now. | [031415-api-76.wav](../../out/findings/F30/clips/031415-api-76.wav) |
| N-11 | en-IN | Dont take this tablet. | none | Do take this tablet. | [031415-api-77.wav](../../out/findings/F30/clips/031415-api-77.wav) |
| N-11 | en-IN | Dont open the door. | none | Don't open the door. | [031415-api-78.wav](../../out/findings/F30/clips/031415-api-78.wav) |
| N-11 | en-IN | Dont pay him now. | none | Don't pay him now. | [031415-api-79.wav](../../out/findings/F30/clips/031415-api-79.wav) |
| N-12 | en-IN | Please dont take this tablet. | none | Please don't take this tablet. | [031415-api-80.wav](../../out/findings/F30/clips/031415-api-80.wav) |
| N-12 | en-IN | We dont need your PIN. | none | We don't need your pin. | [031415-api-81.wav](../../out/findings/F30/clips/031415-api-81.wav) |
| N-12 | en-IN | I dont agree to pay. | none | I don't agree to pay. | [031415-api-82.wav](../../out/findings/F30/clips/031415-api-82.wav) |
| N-12 | en-IN | Please dont take this tablet. | none | Please don't take this tablet. | [031415-api-83.wav](../../out/findings/F30/clips/031415-api-83.wav) |
| N-12 | en-IN | We dont need your PIN. | none | We don't need your pin. | [031415-api-84.wav](../../out/findings/F30/clips/031415-api-84.wav) |
| N-12 | en-IN | I dont agree to pay. | none | I don't agree to pay. | [031415-api-85.wav](../../out/findings/F30/clips/031415-api-85.wav) |
| N-13 | en-IN | Don’t take this tablet. | none | Do not take this tablet. | [031415-api-86.wav](../../out/findings/F30/clips/031415-api-86.wav) |
| N-13 | en-IN | Don`t take this tablet. | none | Don't take this tablet | [031415-api-87.wav](../../out/findings/F30/clips/031415-api-87.wav) |
| N-13 | en-IN | Don´t take this tablet. | none | Don't take this tablet | [031415-api-88.wav](../../out/findings/F30/clips/031415-api-88.wav) |
| N-13 | en-IN | Don t take this tablet. | none | Don't take this tablet. | [031415-api-89.wav](../../out/findings/F30/clips/031415-api-89.wav) |
| N-13 | en-IN | DONT take this tablet. | none | On ti take this tablet | [031415-api-90.wav](../../out/findings/F30/clips/031415-api-90.wav) |
| N-13 | en-IN | Do not take this tablet. | none | Do not take this tablet. | [031415-api-91.wav](../../out/findings/F30/clips/031415-api-91.wav) |
| N-28 | en-IN | Don`t touch the wire. | none | Door, touch the wire. | [032207-api-210.wav](../../out/findings/F30/clips/032207-api-210.wav) |
| N-28 | en-IN | Don´t pay him now. | none | Do pay him now. | [032207-api-211.wav](../../out/findings/F30/clips/032207-api-211.wav) |
| N-28 | en-IN | Can`t come today. | none | Can't come today. | [032207-api-212.wav](../../out/findings/F30/clips/032207-api-212.wav) |
| N-28 | en-IN | Don`t touch the wire. | none | Don't touch the wire. | [032207-api-213.wav](../../out/findings/F30/clips/032207-api-213.wav) |
| N-28 | en-IN | Don´t pay him now. | none | Do pay him now. | [032207-api-214.wav](../../out/findings/F30/clips/032207-api-214.wav) |
| N-28 | en-IN | Can`t come today. | none | Can't come today. | [032207-api-215.wav](../../out/findings/F30/clips/032207-api-215.wav) |

## F31. Joined letters copied from a PDF are silent

**Severity: High.** 'The ﬁre exit' is said as 'The re-exit', 'the ﬁnal notice' as 'the NAL notice', 'Take ﬁve tablets' as 'Take V tablets'. English, two voices.

Source runs: `skill-1798495067986-1` (2026-12-29-032747-api-live). Every request and reply: [F31/evidence.json](F31/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | The ﬁre exit is on the left. | none | The re-exit is on the left. | [032747-api-1.wav](../../out/findings/F31/clips/032747-api-1.wav) |
| N-1 | en-IN | This is the ﬁnal notice. | none | This is the NAL notice. | [032747-api-2.wav](../../out/findings/F31/clips/032747-api-2.wav) |
| N-1 | en-IN | Our oﬃce is closed. | none | Our O C is closed | [032747-api-3.wav](../../out/findings/F31/clips/032747-api-3.wav) |
| N-1 | en-IN | The ﬁre exit is on the left. | none | The re-exit is on the left. | [032747-api-4.wav](../../out/findings/F31/clips/032747-api-4.wav) |
| N-1 | en-IN | This is the ﬁnal notice. | none | This is the NAL notice. | [032747-api-5.wav](../../out/findings/F31/clips/032747-api-5.wav) |
| N-1 | en-IN | Our oﬃce is closed. | none | Our OSH is closed. | [032747-api-6.wav](../../out/findings/F31/clips/032747-api-6.wav) |
| N-2 | en-IN | Go to the ﬁrst ﬂoor. | none | Go to the R S T U D U dot | [032747-api-13.wav](../../out/findings/F31/clips/032747-api-13.wav) |
| N-2 | en-IN | Your ﬂight is late. | none | Your right is late. | [032747-api-14.wav](../../out/findings/F31/clips/032747-api-14.wav) |
| N-2 | en-IN | The oﬀer ends today. | none | The O R ends today. | [032747-api-15.wav](../../out/findings/F31/clips/032747-api-15.wav) |
| N-2 | en-IN | Please conﬁrm now. | none | Please conorm now | [032747-api-16.wav](../../out/findings/F31/clips/032747-api-16.wav) |
| N-2 | en-IN | Take ﬁve tablets. | none | Take V Tablets | [032747-api-17.wav](../../out/findings/F31/clips/032747-api-17.wav) |
| N-2 | en-IN | Take five tablets. | none | Take five tablets. | [032747-api-18.wav](../../out/findings/F31/clips/032747-api-18.wav) |

## F32. Ringed digits are silent

**Severity: High.** 'Press ① for loans' is said as 'Press for loans', 'Take ❷ tablets now' as 'Take tablets now'. English, repeated.

Source runs: `skill-1798494255855-1` (2026-12-29-031415-api-live), `skill-1798493530460-1` (2026-12-29-030210-api-live). Every request and reply: [F32/evidence.json](F32/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-16 | en-IN | Press ① for loans. | none | Press for loans. | [031415-api-109.wav](../../out/findings/F32/clips/031415-api-109.wav) |
| N-16 | en-IN | Do step ② before step ③. | none | Do step before step. | [031415-api-110.wav](../../out/findings/F32/clips/031415-api-110.wav) |
| N-16 | en-IN | Take ❷ tablets now. | none | Take tablets now. | [031415-api-111.wav](../../out/findings/F32/clips/031415-api-111.wav) |
| N-16 | en-IN | Only ⑩ seats are left. | none | Only seats are left. | [031415-api-112.wav](../../out/findings/F32/clips/031415-api-112.wav) |
| N-16 | en-IN | Press ➊ to pay. | none | Press to pay. | [031415-api-113.wav](../../out/findings/F32/clips/031415-api-113.wav) |
| N-16 | en-IN | Press 1 for loans. | none | Press one for loans. | [031415-api-114.wav](../../out/findings/F32/clips/031415-api-114.wav) |
| N-5 | en-IN | Pay ５００ rupees now. | none | Pay five hundred rupees now. | [030210-api-26.wav](../../out/findings/F32/clips/030210-api-26.wav) |
| N-5 | en-IN | Your code is ４８２１. | none | Your code is four eight two one | [030210-api-27.wav](../../out/findings/F32/clips/030210-api-27.wav) |
| N-5 | en-IN | Follow steps ① and ② now. | none | Follow steps and now. | [030210-api-28.wav](../../out/findings/F32/clips/030210-api-28.wav) |
| N-5 | en-IN | This is the 1ˢᵗ notice. | none | This is the one I D A S E | [030210-api-29.wav](../../out/findings/F32/clips/030210-api-29.wav) |
| N-5 | en-IN | Bring ❸ photos. | none | Bring photos. | [030210-api-30.wav](../../out/findings/F32/clips/030210-api-30.wav) |
| N-5 | en-IN | Pay 500 rupees now. | none | Pay five hundred rupees now. | [030210-api-31.wav](../../out/findings/F32/clips/030210-api-31.wav) |

## F33. ⅓, ⅔ and ⅛ are silent and 1⁄2 is said as one two

**Severity: Critical.** 'Take ⅓ tablet' is said as 'Take tablet', 'Take 1⁄2 tablet' as 'Take one two tablet'. Extends F16. ⅓ is silent in all 11 languages; ⅔, ⅛ and 1⁄2 were tried in English only.

Source runs: `skill-1798495067986-1` (2026-12-29-032747-api-live), `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F33/evidence.json](F33/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-9 | en-IN | Take ⅓ tablet. | none | Take tablet | [032747-api-66.wav](../../out/findings/F33/clips/032747-api-66.wav) |
| N-9 | en-IN | Fill ⅔ cup. | none | Fill cup | [032747-api-67.wav](../../out/findings/F33/clips/032747-api-67.wav) |
| N-9 | en-IN | Add ⅛ spoon. | none | Add spoon | [032747-api-68.wav](../../out/findings/F33/clips/032747-api-68.wav) |
| N-9 | en-IN | Take 1⁄2 tablet. | none | Take one two tablet. | [032747-api-69.wav](../../out/findings/F33/clips/032747-api-69.wav) |
| N-9 | en-IN | Take one third tablet. | none | Take one third tablet. | [032747-api-70.wav](../../out/findings/F33/clips/032747-api-70.wav) |
| N-12 | hi-IN | शेयर -2% हुआ। | none | शेयर माइनस दो परसेंट हुआ। | [032747-api-81.wav](../../out/findings/F33/clips/032747-api-81.wav) |
| N-12 | hi-IN | शेयर –2% हुआ। | none | शेयर दो परसेंट हुआ। | [032747-api-82.wav](../../out/findings/F33/clips/032747-api-82.wav) |
| N-12 | hi-IN | बदलाव: -₹1.5 लाख। | none | बदलाव हाँ एक दशमलव पाँच लाख रुपये। | [032747-api-83.wav](../../out/findings/F33/clips/032747-api-83.wav) |
| N-12 | hi-IN | ⅓ गोली लें। | none | गोली लें | [032747-api-84.wav](../../out/findings/F33/clips/032747-api-84.wav) |
| N-12 | hi-IN | कुल ５００ रुपये दें। | none | कुल पाँच सौ रुपये दें। | [032747-api-85.wav](../../out/findings/F33/clips/032747-api-85.wav) |
| N-12 | hi-IN | शेयर माइनस 2% हुआ। | none | शेयर माइनस दो परसेंट हुआ। | [032747-api-86.wav](../../out/findings/F33/clips/032747-api-86.wav) |
| N-1 | hi-IN | .5 mg दवा लें। | none | पाँच मिलीग्राम दवा लें | [034818-api-1.wav](../../out/findings/F33/clips/034818-api-1.wav) |
| N-1 | hi-IN | 1,5 mg दवा लें। | none | पंद्रह मिलीग्राम दवा लें। | [034818-api-2.wav](../../out/findings/F33/clips/034818-api-2.wav) |
| N-1 | hi-IN | 5㎎ दवा लें। | none | पाँच दवा लें | [034818-api-3.wav](../../out/findings/F33/clips/034818-api-3.wav) |
| N-1 | hi-IN | ⅓ दवा लें। | none | दवा लें। | [034818-api-4.wav](../../out/findings/F33/clips/034818-api-4.wav) |
| N-1 | hi-IN | 0.5 mg दवा लें। | none | शून्य दशमलव पाँच मिलीग्राम दवा लें। | [034818-api-5.wav](../../out/findings/F33/clips/034818-api-5.wav) |
| N-2 | ta-IN | .5 mg மருந்து எடுக்கவும். | none | ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-6.wav](../../out/findings/F33/clips/034818-api-6.wav) |
| N-2 | ta-IN | 1,5 mg மருந்து எடுக்கவும். | none | பதினைந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-7.wav](../../out/findings/F33/clips/034818-api-7.wav) |
| N-2 | ta-IN | 5㎎ மருந்து எடுக்கவும். | none | ஐந்து மருந்து எடுக்கவும் | [034818-api-8.wav](../../out/findings/F33/clips/034818-api-8.wav) |
| N-2 | ta-IN | ⅓ மருந்து எடுக்கவும். | none | மருந்து எடுக்கவும் | [034818-api-9.wav](../../out/findings/F33/clips/034818-api-9.wav) |
| N-2 | ta-IN | 0.5 mg மருந்து எடுக்கவும். | none | பூஜ்ஜியம் புள்ளி ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-10.wav](../../out/findings/F33/clips/034818-api-10.wav) |
| N-3 | te-IN | .5 mg మందు తీసుకోండి. | none | ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-11.wav](../../out/findings/F33/clips/034818-api-11.wav) |
| N-3 | te-IN | 1,5 mg మందు తీసుకోండి. | none | పదిహేను మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-12.wav](../../out/findings/F33/clips/034818-api-12.wav) |
| N-3 | te-IN | 5㎎ మందు తీసుకోండి. | none | ఐదు, మందు తీసుకోండి. | [034818-api-13.wav](../../out/findings/F33/clips/034818-api-13.wav) |
| N-3 | te-IN | ⅓ మందు తీసుకోండి. | none | మందు తీసుకోండి | [034818-api-14.wav](../../out/findings/F33/clips/034818-api-14.wav) |
| N-3 | te-IN | 0.5 mg మందు తీసుకోండి. | none | సున్నా దశాంశం ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-15.wav](../../out/findings/F33/clips/034818-api-15.wav) |
| N-4 | bn-IN | .5 mg ওষুধ খান। | none | পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-16.wav](../../out/findings/F33/clips/034818-api-16.wav) |
| N-4 | bn-IN | 1,5 mg ওষুধ খান। | none | পনেরো মিলিগ্রাম ওষুধ খান। | [034818-api-17.wav](../../out/findings/F33/clips/034818-api-17.wav) |
| N-4 | bn-IN | 5㎎ ওষুধ খান। | none | পাঁচ ওষুধ খান | [034818-api-18.wav](../../out/findings/F33/clips/034818-api-18.wav) |
| N-4 | bn-IN | ⅓ ওষুধ খান। | none | ওষুধ খান আহা | [034818-api-19.wav](../../out/findings/F33/clips/034818-api-19.wav) |
| N-4 | bn-IN | 0.5 mg ওষুধ খান। | none | শূন্য দশমিক পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-20.wav](../../out/findings/F33/clips/034818-api-20.wav) |
| N-5 | kn-IN | .5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-21.wav](../../out/findings/F33/clips/034818-api-21.wav) |
| N-5 | kn-IN | 1,5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಹದಿನೈದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-22.wav](../../out/findings/F33/clips/034818-api-22.wav) |
| N-5 | kn-IN | 5㎎ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-23.wav](../../out/findings/F33/clips/034818-api-23.wav) |
| N-5 | kn-IN | ⅓ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-24.wav](../../out/findings/F33/clips/034818-api-24.wav) |
| N-5 | kn-IN | 0.5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಸೊನ್ನೆ ದಶಾಂಶ ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-25.wav](../../out/findings/F33/clips/034818-api-25.wav) |
| N-6 | ml-IN | .5 mg മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-26.wav](../../out/findings/F33/clips/034818-api-26.wav) |
| N-6 | ml-IN | 1,5 mg മരുന്ന് കഴിക്കൂ. | none | പതിനഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-27.wav](../../out/findings/F33/clips/034818-api-27.wav) |
| N-6 | ml-IN | 5㎎ മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മരുന്ന് കഴിക്കൂ | [034818-api-28.wav](../../out/findings/F33/clips/034818-api-28.wav) |
| N-6 | ml-IN | ⅓ മരുന്ന് കഴിക്കൂ. | none | മരുന്ന് കഴിക്കൂ | [034818-api-29.wav](../../out/findings/F33/clips/034818-api-29.wav) |
| N-6 | ml-IN | 0.5 mg മരുന്ന് കഴിക്കൂ. | none | പൂജ്യം ദശാംശം അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-30.wav](../../out/findings/F33/clips/034818-api-30.wav) |
| N-7 | mr-IN | .5 mg औषध घ्या. | none | पाच मिलीग्राम औषध घ्या | [034818-api-31.wav](../../out/findings/F33/clips/034818-api-31.wav) |
| N-7 | mr-IN | 1,5 mg औषध घ्या. | none | पंधरा मिलीग्राम औषध घ्या | [034818-api-32.wav](../../out/findings/F33/clips/034818-api-32.wav) |
| N-7 | mr-IN | 5㎎ औषध घ्या. | none | पाच औषध घ्या | [034818-api-33.wav](../../out/findings/F33/clips/034818-api-33.wav) |
| N-7 | mr-IN | ⅓ औषध घ्या. | none | औषध घ्या | [034818-api-34.wav](../../out/findings/F33/clips/034818-api-34.wav) |
| N-7 | mr-IN | 0.5 mg औषध घ्या. | none | शून्य दशांश पाच मिलीग्राम औषध घ्या | [034818-api-35.wav](../../out/findings/F33/clips/034818-api-35.wav) |
| N-8 | gu-IN | .5 mg દવા લો. | none | પાંચ મિલિગ્રામ દવા લો | [034818-api-36.wav](../../out/findings/F33/clips/034818-api-36.wav) |
| N-8 | gu-IN | 1,5 mg દવા લો. | none | પંદર મિલિગ્રામ દવા લો | [034818-api-37.wav](../../out/findings/F33/clips/034818-api-37.wav) |
| N-8 | gu-IN | 5㎎ દવા લો. | none | પાંચ દવા લો | [034818-api-38.wav](../../out/findings/F33/clips/034818-api-38.wav) |
| N-8 | gu-IN | ⅓ દવા લો. | none | દવા લો | [034818-api-39.wav](../../out/findings/F33/clips/034818-api-39.wav) |
| N-8 | gu-IN | 0.5 mg દવા લો. | none | શૂન્ય દશાંશ પાંચ મિલિગ્રામ દવા લો | [034818-api-40.wav](../../out/findings/F33/clips/034818-api-40.wav) |
| N-9 | pa-IN | .5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-46.wav](../../out/findings/F33/clips/034818-api-46.wav) |
| N-9 | pa-IN | 1,5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਦਰਾਂ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-47.wav](../../out/findings/F33/clips/034818-api-47.wav) |
| N-9 | pa-IN | 5㎎ ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਦਵਾਈ ਲਓ | [034818-api-48.wav](../../out/findings/F33/clips/034818-api-48.wav) |
| N-9 | pa-IN | ⅓ ਦਵਾਈ ਲਓ। | none | ਦਵਾਈ ਲਓ। | [034818-api-49.wav](../../out/findings/F33/clips/034818-api-49.wav) |
| N-9 | pa-IN | 0.5 mg ਦਵਾਈ ਲਓ। | none | ਸਿਫ਼ਰ ਦਸ਼ਮਲਵ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-50.wav](../../out/findings/F33/clips/034818-api-50.wav) |
| N-10 | od-IN | .5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-56.wav](../../out/findings/F33/clips/034818-api-56.wav) |
| N-10 | od-IN | 1,5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପନ୍ଦର ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-57.wav](../../out/findings/F33/clips/034818-api-57.wav) |
| N-10 | od-IN | 5㎎ ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-58.wav](../../out/findings/F33/clips/034818-api-58.wav) |
| N-10 | od-IN | ⅓ ଔଷଧ ନିଅନ୍ତୁ। | none | ଔଷଧ ନିଅନ୍ତୁ | [034818-api-59.wav](../../out/findings/F33/clips/034818-api-59.wav) |
| N-10 | od-IN | 0.5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ଶୂନ୍ୟ ଦଶମିକ ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-60.wav](../../out/findings/F33/clips/034818-api-60.wav) |
| N-11 | en-IN | Take .5 mg now. | none | Take five milligram now. | [034818-api-61.wav](../../out/findings/F33/clips/034818-api-61.wav) |
| N-11 | en-IN | Take 1,5 mg now. | none | Take fifteen milligram now. | [034818-api-62.wav](../../out/findings/F33/clips/034818-api-62.wav) |
| N-11 | en-IN | Take 5㎎ now. | none | Take five now. | [034818-api-63.wav](../../out/findings/F33/clips/034818-api-63.wav) |
| N-11 | en-IN | Take ⅓ now. | none | Take now. | [034818-api-64.wav](../../out/findings/F33/clips/034818-api-64.wav) |
| N-11 | en-IN | Take 0.5 mg now. | none | Take zero point five milligram now. | [034818-api-65.wav](../../out/findings/F33/clips/034818-api-65.wav) |

## F34. 5 g is said as the letter G

**Severity: High.** '2 g' of a medicine is said as 'two G', as in 5G. Ten Indian languages and sometimes English; two voices in en, hi, te, bn, mr. '5 mg' is correct.

Source runs: `skill-1798494258601-1` (2026-12-29-031418-api-live), `skill-1798493923853-1` (2026-12-29-030843-api-live). Every request and reply: [F34/evidence.json](F34/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-4 | en-IN | Add 5 g of salt. | none | Add five gram of salt. | [031418-api-37.wav](../../out/findings/F34/clips/031418-api-37.wav) |
| N-4 | en-IN | Give 2 g of the powder. | none | Give two g of the powder. | [031418-api-38.wav](../../out/findings/F34/clips/031418-api-38.wav) |
| N-4 | en-IN | Take 1 g twice a day. | none | Take one g twice a day. | [031418-api-39.wav](../../out/findings/F34/clips/031418-api-39.wav) |
| N-4 | en-IN | Add 5 g of salt. | none | Add five gram of salt | [031418-api-40.wav](../../out/findings/F34/clips/031418-api-40.wav) |
| N-4 | en-IN | Give 2 g of the powder. | none | Give two g of the powder. | [031418-api-41.wav](../../out/findings/F34/clips/031418-api-41.wav) |
| N-4 | en-IN | Take 1 g twice a day. | none | Take one g twice a day. | [031418-api-42.wav](../../out/findings/F34/clips/031418-api-42.wav) |
| N-5 | hi-IN | 2 g पाउडर दें। | none | दो जी पाउडर दें। | [031418-api-43.wav](../../out/findings/F34/clips/031418-api-43.wav) |
| N-5 | hi-IN | दिन में 1 g दवा लें। | none | दिन में एक जी दवा लें। | [031418-api-44.wav](../../out/findings/F34/clips/031418-api-44.wav) |
| N-5 | hi-IN | 10 g चीनी डालें। | none | दस जी चीनी डालें। | [031418-api-45.wav](../../out/findings/F34/clips/031418-api-45.wav) |
| N-5 | hi-IN | 2 g पाउडर दें। | none | दोजी पाउडर दें। | [031418-api-46.wav](../../out/findings/F34/clips/031418-api-46.wav) |
| N-5 | hi-IN | दिन में 1 g दवा लें। | none | दिन में एक जी दबा लें। | [031418-api-47.wav](../../out/findings/F34/clips/031418-api-47.wav) |
| N-5 | hi-IN | 10 g चीनी डालें। | none | दस जी चीनी डालें। | [031418-api-48.wav](../../out/findings/F34/clips/031418-api-48.wav) |
| N-6 | ta-IN | 2 g பொடி கொடுக்கவும். | none | இரண்டு ஜி பொடி கொடுக்கவும் | [031418-api-49.wav](../../out/findings/F34/clips/031418-api-49.wav) |
| N-6 | ta-IN | தினமும் 1 g மருந்து. | none | தினமும் ஒன்று ஜி மருந்து | [031418-api-50.wav](../../out/findings/F34/clips/031418-api-50.wav) |
| N-6 | ta-IN | 10 g சர்க்கரை சேர்க்கவும். | none | பத்து ஜி சர்க்கரை சேர்க்கவும் | [031418-api-51.wav](../../out/findings/F34/clips/031418-api-51.wav) |
| N-6 | ta-IN | 2 g பொடி கொடுக்கவும். | none | இரண்டு ஜி பொடி கொடுக்கவும் | [031418-api-52.wav](../../out/findings/F34/clips/031418-api-52.wav) |
| N-6 | ta-IN | தினமும் 1 g மருந்து. | none | தினமும் ஒன்று ஜி மருந்து | [031418-api-53.wav](../../out/findings/F34/clips/031418-api-53.wav) |
| N-6 | ta-IN | 10 g சர்க்கரை சேர்க்கவும். | none | பத்து ஜி சர்க்கரை சேர்க்கவும் | [031418-api-54.wav](../../out/findings/F34/clips/031418-api-54.wav) |
| N-7 | te-IN | 2 g పొడి ఇవ్వండి. | none | రెండు జీ పొడి ఇవ్వండి | [031418-api-55.wav](../../out/findings/F34/clips/031418-api-55.wav) |
| N-7 | te-IN | రోజూ 1 g మందు. | none | రోజూ ఒకటి జీ మందు | [031418-api-56.wav](../../out/findings/F34/clips/031418-api-56.wav) |
| N-7 | te-IN | 10 g చక్కెర వేయండి. | none | పది జీ చక్కెర వేయండి | [031418-api-57.wav](../../out/findings/F34/clips/031418-api-57.wav) |
| N-7 | te-IN | 2 g పొడి ఇవ్వండి. | none | రెండు జీ పొడి ఇవ్వండి. | [031418-api-58.wav](../../out/findings/F34/clips/031418-api-58.wav) |
| N-7 | te-IN | రోజూ 1 g మందు. | none | రోజు ఒకటి జీ మందు. | [031418-api-59.wav](../../out/findings/F34/clips/031418-api-59.wav) |
| N-7 | te-IN | 10 g చక్కెర వేయండి. | none | పది జీ చక్కెర వేయండి. | [031418-api-60.wav](../../out/findings/F34/clips/031418-api-60.wav) |
| N-8 | bn-IN | 2 g পাউডার দিন। | none | তৈজি পাউডার দিন | [031418-api-61.wav](../../out/findings/F34/clips/031418-api-61.wav) |
| N-8 | bn-IN | রোজ 1 g ওষুধ খান। | none | রোজ এক চি ওষুধ খান | [031418-api-62.wav](../../out/findings/F34/clips/031418-api-62.wav) |
| N-8 | bn-IN | 10 g চিনি দিন। | none | দশ জি চিনি দিন | [031418-api-63.wav](../../out/findings/F34/clips/031418-api-63.wav) |
| N-8 | bn-IN | 2 g পাউডার দিন। | none | দুই জি পাউডার দিন | [031418-api-64.wav](../../out/findings/F34/clips/031418-api-64.wav) |
| N-8 | bn-IN | রোজ 1 g ওষুধ খান। | none | রোজ এক জি ওষুধ খান। | [031418-api-65.wav](../../out/findings/F34/clips/031418-api-65.wav) |
| N-8 | bn-IN | 10 g চিনি দিন। | none | দশ জি চিনি দিন | [031418-api-66.wav](../../out/findings/F34/clips/031418-api-66.wav) |
| N-9 | mr-IN | 2 g पावडर द्या. | none | दोन जी पावडर द्या | [031418-api-67.wav](../../out/findings/F34/clips/031418-api-67.wav) |
| N-9 | mr-IN | रोज 1 g औषध घ्या. | none | रोज एक जी औषध घ्या | [031418-api-68.wav](../../out/findings/F34/clips/031418-api-68.wav) |
| N-9 | mr-IN | 10 g साखर घाला. | none | दहा जी साखर घाला | [031418-api-69.wav](../../out/findings/F34/clips/031418-api-69.wav) |
| N-9 | mr-IN | 2 g पावडर द्या. | none | दोन जी पावडर द्या | [031418-api-70.wav](../../out/findings/F34/clips/031418-api-70.wav) |
| N-9 | mr-IN | रोज 1 g औषध घ्या. | none | रोज एक जी औषध घ्या | [031418-api-71.wav](../../out/findings/F34/clips/031418-api-71.wav) |
| N-9 | mr-IN | 10 g साखर घाला. | none | दहा जी साखर घाला | [031418-api-72.wav](../../out/findings/F34/clips/031418-api-72.wav) |
| N-1 | hi-IN | इसमें 5 g नमक डालें। | none | इसमें पाँच जी नमक डालें। | [030843-api-1.wav](../../out/findings/F34/clips/030843-api-1.wav) |
| N-1 | hi-IN | रोज़ 2 L पानी पिएं। | none | रोज़ दो एल पानी पिएं। | [030843-api-2.wav](../../out/findings/F34/clips/030843-api-2.wav) |
| N-1 | hi-IN | 100 m आगे चलें। | none | एक सौ मैन आगे चले | [030843-api-3.wav](../../out/findings/F34/clips/030843-api-3.wav) |
| N-1 | hi-IN | 30 min रुकें। | none | तीस मिनट रुकें। | [030843-api-4.wav](../../out/findings/F34/clips/030843-api-4.wav) |
| N-1 | hi-IN | 2 hrs बाद दवा लें। | none | दो आवर्स बाद दवा लें। | [030843-api-5.wav](../../out/findings/F34/clips/030843-api-5.wav) |
| N-1 | hi-IN | इसमें 5 ग्राम नमक डालें। | none | इसमें पाँच ग्राम नमक डालें। | [030843-api-6.wav](../../out/findings/F34/clips/030843-api-6.wav) |
| N-2 | bn-IN | এতে 5 g লবণ দিন। | none | এতে পাঁচ জি লবণ দিন | [030843-api-7.wav](../../out/findings/F34/clips/030843-api-7.wav) |
| N-2 | bn-IN | রোজ 2 L জল খান। | none | রোজ দুই এল জল খান | [030843-api-8.wav](../../out/findings/F34/clips/030843-api-8.wav) |
| N-2 | bn-IN | 100 m সামনে যান। | none | একশো এম সামনে যান | [030843-api-9.wav](../../out/findings/F34/clips/030843-api-9.wav) |
| N-2 | bn-IN | 30 min অপেক্ষা করুন। | none | ত্রিশ মিনিট অপেক্ষা করুন | [030843-api-10.wav](../../out/findings/F34/clips/030843-api-10.wav) |
| N-2 | bn-IN | 2 hrs পরে ওষুধ খান। | none | দুই আওয়ার্স পরে ওষুধ খান | [030843-api-11.wav](../../out/findings/F34/clips/030843-api-11.wav) |
| N-2 | bn-IN | এতে 5 গ্রাম লবণ দিন। | none | এতে পাঁচ গ্রাম লবণ দিন। | [030843-api-12.wav](../../out/findings/F34/clips/030843-api-12.wav) |
| N-3 | ta-IN | இதில் 5 g உப்பு சேர்க்கவும். | none | இதில் ஐந்து ஜி உப்பு சேர்க்கவும் | [030843-api-13.wav](../../out/findings/F34/clips/030843-api-13.wav) |
| N-3 | ta-IN | தினமும் 2 L தண்ணீர் குடிக்கவும். | none | தினமும் இரண்டு எல் தண்ணீர் குடிக்கவும் | [030843-api-14.wav](../../out/findings/F34/clips/030843-api-14.wav) |
| N-3 | ta-IN | 100 m முன்னே செல்லவும். | none | நூறு முன்னே செல்லவும் | [030843-api-15.wav](../../out/findings/F34/clips/030843-api-15.wav) |
| N-3 | ta-IN | 30 min காத்திருக்கவும். | none | முப்பது மினிட் காத்திருக்கவும் | [030843-api-16.wav](../../out/findings/F34/clips/030843-api-16.wav) |
| N-3 | ta-IN | 2 hrs கழித்து மருந்து சாப்பிடவும். | none | இரண்டு ஹவர்ஸ் கழித்து மருந்து சாப்பிடவும் | [030843-api-17.wav](../../out/findings/F34/clips/030843-api-17.wav) |
| N-3 | ta-IN | இதில் 5 கிராம் உப்பு சேர்க்கவும். | none | இதில் ஐந்து கிராம் உப்பு சேர்க்கவும் | [030843-api-18.wav](../../out/findings/F34/clips/030843-api-18.wav) |
| N-4 | te-IN | ఇందులో 5 g ఉప్పు వేయండి. | none | ఇందులో ఐదు జీ ఉప్పు వేయండి | [030843-api-19.wav](../../out/findings/F34/clips/030843-api-19.wav) |
| N-4 | te-IN | రోజూ 2 L నీళ్లు తాగండి. | none | రోజూ రెండు ఎల్ నీళ్ళు తాగండి | [030843-api-20.wav](../../out/findings/F34/clips/030843-api-20.wav) |
| N-4 | te-IN | 100 m ముందుకు వెళ్ళండి. | none | వంద ఎం ముందుకు వెళ్ళండి | [030843-api-21.wav](../../out/findings/F34/clips/030843-api-21.wav) |
| N-4 | te-IN | 30 min ఆగండి. | none | ముప్పై మినిట్ ఆగండి | [030843-api-22.wav](../../out/findings/F34/clips/030843-api-22.wav) |
| N-4 | te-IN | 2 hrs తర్వాత మందు వేసుకోండి. | none | రెండు అవర్స్ తర్వాత మందు వేసుకోండి | [030843-api-23.wav](../../out/findings/F34/clips/030843-api-23.wav) |
| N-4 | te-IN | ఇందులో 5 గ్రాముల ఉప్పు వేయండి. | none | ఇందులో ఐదు గ్రాముల ఉప్పు వేయండి | [030843-api-24.wav](../../out/findings/F34/clips/030843-api-24.wav) |
| N-5 | kn-IN | ಇದಕ್ಕೆ 5 g ಉಪ್ಪು ಹಾಕಿ. | none | ಇದಕ್ಕೆ ಐದು ಗು ಉಪ್ಪು ಹಾಕಿ | [030843-api-25.wav](../../out/findings/F34/clips/030843-api-25.wav) |
| N-5 | kn-IN | ದಿನಾ 2 L ನೀರು ಕುಡಿಯಿರಿ. | none | ದಿನಾ ಎರಡು ಎಲ್ ನೀರು ಕುಡಿಯಿರಿ | [030843-api-26.wav](../../out/findings/F34/clips/030843-api-26.wav) |
| N-5 | kn-IN | 100 m ಮುಂದೆ ಹೋಗಿ. | none | ನೂರು ಎಂ ಮುಂದೆ ಹೋಗಿ | [030843-api-27.wav](../../out/findings/F34/clips/030843-api-27.wav) |
| N-5 | kn-IN | 30 min ಕಾಯಿರಿ. | none | ಮೂವತ್ತು ಮಿನಿಟ್ ಕಾಯಿರಿ | [030843-api-28.wav](../../out/findings/F34/clips/030843-api-28.wav) |
| N-5 | kn-IN | 2 hrs ನಂತರ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಎರಡು ಅವರ್ಸ್ ನಂತರ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [030843-api-29.wav](../../out/findings/F34/clips/030843-api-29.wav) |
| N-5 | kn-IN | ಇದಕ್ಕೆ 5 ಗ್ರಾಂ ಉಪ್ಪು ಹಾಕಿ. | none | ಇದಕ್ಕೆ ಐದು ಗ್ರಾಂ ಉಪ್ಪು ಹಾಕಿ | [030843-api-30.wav](../../out/findings/F34/clips/030843-api-30.wav) |
| N-6 | ml-IN | ഇതിൽ 5 g ഉപ്പ് ചേർക്കുക. | none | ഇതിൽ അഞ്ച് ഉപ്പ് ചേർക്കുക | [030843-api-31.wav](../../out/findings/F34/clips/030843-api-31.wav) |
| N-6 | ml-IN | ദിവസവും 2 L വെള്ളം കുടിക്കുക. | none | ദിവസവും രണ്ട് എൽ വെള്ളം കുടിക്കുക | [030843-api-32.wav](../../out/findings/F34/clips/030843-api-32.wav) |
| N-6 | ml-IN | 100 m മുന്നോട്ട് പോകുക. | none | നൂറ് എം ഫോ മുന്നോട്ട് പോവുക | [030843-api-33.wav](../../out/findings/F34/clips/030843-api-33.wav) |
| N-6 | ml-IN | 30 min കാത്തിരിക്കുക. | none | മുപ്പത് മിനിറ്റ് കാത്തിരിക്കുക | [030843-api-34.wav](../../out/findings/F34/clips/030843-api-34.wav) |
| N-6 | ml-IN | 2 hrs കഴിഞ്ഞ് മരുന്ന് കഴിക്കുക. | none | രണ്ട് ഹവേഴ്സ് കഴിഞ്ഞ് മരുന്ന് കഴിക്കുക | [030843-api-35.wav](../../out/findings/F34/clips/030843-api-35.wav) |
| N-6 | ml-IN | ഇതിൽ 5 ഗ്രാം ഉപ്പ് ചേർക്കുക. | none | ഇതിൽ അഞ്ച് ഗ്രാം ഉപ്പ് ചേർക്കുക | [030843-api-36.wav](../../out/findings/F34/clips/030843-api-36.wav) |
| N-7 | mr-IN | यात 5 g मीठ घाला. | none | यात पाच जी मीठ घाला | [030843-api-37.wav](../../out/findings/F34/clips/030843-api-37.wav) |
| N-7 | mr-IN | रोज 2 L पाणी प्या. | none | रोज दोन एल पाणी प्या | [030843-api-38.wav](../../out/findings/F34/clips/030843-api-38.wav) |
| N-7 | mr-IN | 100 m पुढे जा. | none | शंभर एम पुढे जा | [030843-api-39.wav](../../out/findings/F34/clips/030843-api-39.wav) |
| N-7 | mr-IN | 30 min थांबा. | none | तीस मिनिट थांबा | [030843-api-40.wav](../../out/findings/F34/clips/030843-api-40.wav) |
| N-7 | mr-IN | 2 hrs नंतर औषध घ्या. | none | दोन अवर्स नंतर औषध घ्या | [030843-api-41.wav](../../out/findings/F34/clips/030843-api-41.wav) |
| N-7 | mr-IN | यात 5 ग्रॅम मीठ घाला. | none | यात पाच ग्रॅम मीठ घाला | [030843-api-42.wav](../../out/findings/F34/clips/030843-api-42.wav) |
| N-8 | gu-IN | આમાં 5 g મીઠું નાખો. | none | આમાં પાંચ જી મીઠું નાખો | [030843-api-43.wav](../../out/findings/F34/clips/030843-api-43.wav) |
| N-8 | gu-IN | રોજ 2 L પાણી પીઓ. | none | રોજ બે એલ પાણી પીઓ | [030843-api-44.wav](../../out/findings/F34/clips/030843-api-44.wav) |
| N-8 | gu-IN | 100 m આગળ જાઓ. | none | એક સો એમ આગળ જાઓ | [030843-api-45.wav](../../out/findings/F34/clips/030843-api-45.wav) |
| N-8 | gu-IN | 30 min રાહ જુઓ. | none | ત્રીસ મિનિટ રાહ જુઓ | [030843-api-46.wav](../../out/findings/F34/clips/030843-api-46.wav) |
| N-8 | gu-IN | 2 hrs પછી દવા લો. | none | બે આવર્સ પછી દવા લો | [030843-api-47.wav](../../out/findings/F34/clips/030843-api-47.wav) |
| N-8 | gu-IN | આમાં 5 ગ્રામ મીઠું નાખો. | none | આમાં પાંચ ગ્રામ મીઠું નાખો | [030843-api-48.wav](../../out/findings/F34/clips/030843-api-48.wav) |
| N-9 | pa-IN | ਇਸ ਵਿੱਚ 5 g ਲੂਣ ਪਾਓ। | none | ਇਸ ਵਿੱਚ ਪੰਜ ਜੀ ਲੂਣ ਪਾਓ। | [030843-api-49.wav](../../out/findings/F34/clips/030843-api-49.wav) |
| N-9 | pa-IN | ਰੋਜ਼ 2 L ਪਾਣੀ ਪੀਓ। | none | ਰੋਜ਼ ਦੋ ਐਲ ਪਾਣੀ ਪੀਓ। | [030843-api-50.wav](../../out/findings/F34/clips/030843-api-50.wav) |
| N-9 | pa-IN | 100 m ਅੱਗੇ ਜਾਓ। | none | ਸੌ ਐੱਮ ਅੱਗੇ ਜਾਓ। | [030843-api-51.wav](../../out/findings/F34/clips/030843-api-51.wav) |
| N-9 | pa-IN | 30 min ਰੁਕੋ। | none | ਤੀਹ ਮਿੰਟ ਰੁਕੋ | [030843-api-52.wav](../../out/findings/F34/clips/030843-api-52.wav) |
| N-9 | pa-IN | 2 hrs ਬਾਅਦ ਦਵਾਈ ਲਓ। | none | ਦੋ ਆਵਰਜ਼ ਬਾਅਦ ਦਵਾਈ ਲਓ | [030843-api-53.wav](../../out/findings/F34/clips/030843-api-53.wav) |
| N-9 | pa-IN | ਇਸ ਵਿੱਚ 5 ਗ੍ਰਾਮ ਲੂਣ ਪਾਓ। | none | ਇਸ ਵਿੱਚ ਪੰਜ ਗ੍ਰਾਮ ਲੂਣ ਪਾਓ | [030843-api-54.wav](../../out/findings/F34/clips/030843-api-54.wav) |
| N-10 | od-IN | ଏଥିରେ 5 g ଲୁଣ ଦିଅନ୍ତୁ। | none | ଏଥିରେ ପାଞ୍ଚ ଜି ଲୁଣ ଦିଅନ୍ତୁ | [030843-api-55.wav](../../out/findings/F34/clips/030843-api-55.wav) |
| N-10 | od-IN | ପ୍ରତିଦିନ 2 L ପାଣି ପିଅନ୍ତୁ। | none | ପ୍ରତିଦିନ ଦୁଇ ଏଲ୍ ପାଣି ପିଅନ୍ତୁ। | [030843-api-56.wav](../../out/findings/F34/clips/030843-api-56.wav) |
| N-10 | od-IN | 100 m ଆଗକୁ ଯାଆନ୍ତୁ। | none | ଶହେ ମେ ଆଗକୁ ଯାଆନ୍ତୁ | [030843-api-57.wav](../../out/findings/F34/clips/030843-api-57.wav) |
| N-10 | od-IN | 30 min ଅପେକ୍ଷା କରନ୍ତୁ। | none | ତିରିଶ ମିନିଟ୍ ଅପେକ୍ଷା କରନ୍ତୁ। | [030843-api-58.wav](../../out/findings/F34/clips/030843-api-58.wav) |
| N-10 | od-IN | 2 hrs ପରେ ଔଷଧ ଖାଆନ୍ତୁ। | none | ଦି ଆୱାର୍ସ ପରେ ଔଷଧ ଖାଆନ୍ତୁ | [030843-api-59.wav](../../out/findings/F34/clips/030843-api-59.wav) |
| N-10 | od-IN | ଏଥିରେ 5 ଗ୍ରାମ ଲୁଣ ଦିଅନ୍ତୁ। | none | ଏଥିରେ ପାଞ୍ଚ ଗ୍ରାମ୍ ଲୁଣ ଦିଅନ୍ତୁ | [030843-api-60.wav](../../out/findings/F34/clips/030843-api-60.wav) |
| N-11 | en-IN | Add 5 g salt. | none | Add five gram salt | [030843-api-61.wav](../../out/findings/F34/clips/030843-api-61.wav) |
| N-11 | en-IN | Drink 2 L water daily. | none | Drink two liter water daily | [030843-api-62.wav](../../out/findings/F34/clips/030843-api-62.wav) |
| N-11 | en-IN | Walk 100 m ahead. | none | Walk one hundred m ahead. | [030843-api-63.wav](../../out/findings/F34/clips/030843-api-63.wav) |
| N-11 | en-IN | Wait for 30 s. | none | Wait for thirties | [030843-api-64.wav](../../out/findings/F34/clips/030843-api-64.wav) |
| N-11 | en-IN | Come back in 2 h. | none | Come back in two h | [030843-api-65.wav](../../out/findings/F34/clips/030843-api-65.wav) |
| N-11 | en-IN | Add 5 grams salt. | none | Add five grams salt | [030843-api-66.wav](../../out/findings/F34/clips/030843-api-66.wav) |

## F35. A date with a two-digit year is not said as a date

**Severity: High.** '12/03/26' is said as 'twelve by zero three by twenty six' and '5.1.26' as 'five point one point two six'. All 11 languages. '12/03/2026' is correct.

Source runs: `skill-1798495070620-1` (2026-12-29-032750-api-live), `skill-1798494669292-1` (2026-12-29-032109-api-live). Every request and reply: [F35/evidence.json](F35/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-30 | kn-IN | ನಿಮ್ಮ ದಿನಾಂಕ 12/03/26. | none | ನಿಮ್ಮ ದಿನಾಂಕ ಹನ್ನೆರಡು ಬೈ ಸೊನ್ನೆ ಮೂರು ಬೈ ಇಪ್ಪತ್ತಾರು | [032750-api-200.wav](../../out/findings/F35/clips/032750-api-200.wav) |
| N-30 | kn-IN | ನಿಮ್ಮ ದಿನಾಂಕ 5.1.26. | none | ನಿಮ್ಮ ದಿನಾಂಕ ಐದು ಪಾಯಿಂಟ್ ಒಂದು ಪಾಯಿಂಟ್ ಎರಡು ಆರು | [032750-api-201.wav](../../out/findings/F35/clips/032750-api-201.wav) |
| N-30 | kn-IN | ನಿಮ್ಮ ದಿನಾಂಕ 25/12/26. | none | ನಿಮ್ಮ ದಿನಾಂಕ ಇಪ್ಪತ್ತೈದು ಬೈ ಹನ್ನೆರಡು ಬೈ ಇಪ್ಪತ್ತಾರು | [032750-api-202.wav](../../out/findings/F35/clips/032750-api-202.wav) |
| N-30 | kn-IN | ನಿಮ್ಮ ದಿನಾಂಕ 12/03/2026. | none | ನಿಮ್ಮ ದಿನಾಂಕ ಮಾರ್ಚ್ ಹನ್ನೆರಡು ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತಾರು | [032750-api-203.wav](../../out/findings/F35/clips/032750-api-203.wav) |
| N-31 | ml-IN | നിങ്ങളുടെ തീയതി 12/03/26. | none | നിങ്ങളുടെ തീയതി പന്ത്രണ്ട് ബൈ പൂജ്യം മൂന്ന് ബൈ ഇരുപത്തി ആറ് | [032750-api-208.wav](../../out/findings/F35/clips/032750-api-208.wav) |
| N-31 | ml-IN | നിങ്ങളുടെ തീയതി 5.1.26. | none | നിങ്ങളുടെ തീയതി അഞ്ച് പോയിന്റ് ഒന്ന് പോയിന്റ് രണ്ട് ആറ് | [032750-api-209.wav](../../out/findings/F35/clips/032750-api-209.wav) |
| N-31 | ml-IN | നിങ്ങളുടെ തീയതി 25/12/26. | none | നിങ്ങളുടെ തീയതി ഇരുപത്തിയഞ്ച് ബൈ പന്ത്രണ്ട് ബൈ ഇരുപത്തി ആറ് | [032750-api-210.wav](../../out/findings/F35/clips/032750-api-210.wav) |
| N-31 | ml-IN | നിങ്ങളുടെ തീയതി 12/03/2026. | none | നിങ്ങളുടെ തീയതി മാർച്ച് പന്ത്രണ്ട് രണ്ടായിരത്തി ഇരുപത്തി ആറ് | [032750-api-211.wav](../../out/findings/F35/clips/032750-api-211.wav) |
| N-32 | mr-IN | तुमची तारीख 12/03/26 आहे. | none | तुमची तारीख बारा बाय शून्य तीन बाय सव्वीस आहे | [032750-api-216.wav](../../out/findings/F35/clips/032750-api-216.wav) |
| N-32 | mr-IN | तुमची तारीख 5.1.26 आहे. | none | तुमची तारीख पाच पॉईंट एक पॉईंट दोन सहा आहे | [032750-api-217.wav](../../out/findings/F35/clips/032750-api-217.wav) |
| N-32 | mr-IN | तुमची तारीख 25/12/26 आहे. | none | तुमची तारीख पंचवीस बाय बारा बाय सव्वीस आहे | [032750-api-218.wav](../../out/findings/F35/clips/032750-api-218.wav) |
| N-32 | mr-IN | तुमची तारीख 12/03/2026 आहे. | none | तुमची तारीख बारा मार्च दोन हजार सव्वीस आहे | [032750-api-219.wav](../../out/findings/F35/clips/032750-api-219.wav) |
| N-33 | gu-IN | તમારી તારીખ 12/03/26 છે. | none | તમારી તારીખ બાર બાય શૂન્ય ત્રણ બાય છવ્વીસ છે | [032750-api-220.wav](../../out/findings/F35/clips/032750-api-220.wav) |
| N-33 | gu-IN | તમારી તારીખ 5.1.26 છે. | none | તમારી તારીખ પાંચ પોઇન્ટ એક પોઇન્ટ બે છ છે | [032750-api-221.wav](../../out/findings/F35/clips/032750-api-221.wav) |
| N-33 | gu-IN | તમારી તારીખ 25/12/26 છે. | none | તમારી તારીખ પચ્ચીસ બાય બાર બાય છવ્વીસ છે | [032750-api-222.wav](../../out/findings/F35/clips/032750-api-222.wav) |
| N-33 | gu-IN | તમારી તારીખ 12/03/2026 છે. | none | તમારી તારીખ બાર માર્ચ બે હજાર છવ્વીસ છે | [032750-api-223.wav](../../out/findings/F35/clips/032750-api-223.wav) |
| N-34 | pa-IN | ਤੁਹਾਡੀ ਤਾਰੀਖ਼ 12/03/26 ਹੈ। | none | ਤੁਹਾਡੀ ਤਾਰੀਖ ਬਾਰਾਂ ਬਾਈ ਸਿਫ਼ਰ ਤਿੰਨ ਬਾਈ ਛੱਬੀ ਹੈ। | [032750-api-228.wav](../../out/findings/F35/clips/032750-api-228.wav) |
| N-34 | pa-IN | ਤੁਹਾਡੀ ਤਾਰੀਖ਼ 5.1.26 ਹੈ। | none | ਤੁਹਾਡੀ ਤਾਰੀਖ ਪੰਜ ਪੁਆਇੰਟ ਇੱਕ ਪੁਆਇੰਟ ਦੋ ਛੇ ਹੈ। | [032750-api-229.wav](../../out/findings/F35/clips/032750-api-229.wav) |
| N-34 | pa-IN | ਤੁਹਾਡੀ ਤਾਰੀਖ਼ 25/12/26 ਹੈ। | none | ਤੁਹਾਡੀ ਤਾਰੀਖ ਪੱਚੀ ਬਾਏ ਬਾਰਾਂ ਬਾਏ ਛੱਬੀ ਹੈ। | [032750-api-230.wav](../../out/findings/F35/clips/032750-api-230.wav) |
| N-34 | pa-IN | ਤੁਹਾਡੀ ਤਾਰੀਖ਼ 12/03/2026 ਹੈ। | none | ਤੁਹਾਡੀ ਤਾਰੀਖ ਬਾਰਾਂ ਮਾਰਚ ਦੋ ਹਜ਼ਾਰ ਛੱਬੀ ਹੈ। | [032750-api-231.wav](../../out/findings/F35/clips/032750-api-231.wav) |
| N-35 | od-IN | ଆପଣଙ୍କ ତାରିଖ 12/03/26। | none | ଆପଣଙ୍କ ତାରିଖ ବାର ବାଏ ଶୂନ୍ୟ ତିନି ବାଏ ଛବିଶ | [032750-api-232.wav](../../out/findings/F35/clips/032750-api-232.wav) |
| N-35 | od-IN | ଆପଣଙ୍କ ତାରିଖ 5.1.26। | none | ଆପଣଙ୍କ ତାରିଖ ପାଞ୍ଚ ପଏଣ୍ଟ ଏକ ପଏଣ୍ଟ ଦୁଇ ଛଅ | [032750-api-233.wav](../../out/findings/F35/clips/032750-api-233.wav) |
| N-35 | od-IN | ଆପଣଙ୍କ ତାରିଖ 25/12/26। | none | ଆପଣଙ୍କ ତାରିଖ ପଚିଶ ବାଇ ବାର ବାଇ ଛବିଶ | [032750-api-234.wav](../../out/findings/F35/clips/032750-api-234.wav) |
| N-35 | od-IN | ଆପଣଙ୍କ ତାରିଖ 12/03/2026। | none | ଆପଣଙ୍କ ତାରିଖ ବାର ମାର୍ଚ୍ଚ ଦୁଇ ହଜାର ଛବିଶ | [032750-api-235.wav](../../out/findings/F35/clips/032750-api-235.wav) |
| N-36 | en-IN | Your visit is on 12/03/26. | none | Your visit is on twelve by zero three by twenty six. | [032750-api-240.wav](../../out/findings/F35/clips/032750-api-240.wav) |
| N-36 | en-IN | Your visit is on 5.1.26. | none | Your visit is on five point one point two six | [032750-api-241.wav](../../out/findings/F35/clips/032750-api-241.wav) |
| N-36 | en-IN | Your visit is on 25/12/26. | none | Your visit is on twenty five by twelve by twenty six. | [032750-api-242.wav](../../out/findings/F35/clips/032750-api-242.wav) |
| N-36 | en-IN | Your visit is on 12/03/2026. | none | Your visit is on twelve March twenty twenty six. | [032750-api-243.wav](../../out/findings/F35/clips/032750-api-243.wav) |
| N-37 | hi-IN | आपकी तारीख 12/03/26 है। | none | आपकी तारीख बारह बाय शून्य तीन बाय छब्बीस है। | [032750-api-248.wav](../../out/findings/F35/clips/032750-api-248.wav) |
| N-37 | hi-IN | आपकी तारीख 5.1.26 है। | none | आपकी तारीख़ पाँच पॉइंट एक पॉइंट दो छह है। | [032750-api-249.wav](../../out/findings/F35/clips/032750-api-249.wav) |
| N-37 | hi-IN | आपकी तारीख 25/12/26 है। | none | आपकी तारीख पच्चीस बाय बारह बाय छब्बीस है। | [032750-api-250.wav](../../out/findings/F35/clips/032750-api-250.wav) |
| N-37 | hi-IN | आपकी तारीख 12/03/2026 है। | none | आपकी तारीख़ बारह मार्च दो हज़ार छब्बीस है। | [032750-api-251.wav](../../out/findings/F35/clips/032750-api-251.wav) |
| N-14 | en-IN | Your visit is on 05.01.2026. | none | Your visit is on fifth January twenty twenty six. | [032109-api-123.wav](../../out/findings/F35/clips/032109-api-123.wav) |
| N-14 | en-IN | Your visit is on 5-1-2026. | none | Your visit is on fifth January twenty twenty six. | [032109-api-124.wav](../../out/findings/F35/clips/032109-api-124.wav) |
| N-14 | en-IN | Your visit is on 2026-01-05. | none | Your visit is on fifth January twenty twenty six. | [032109-api-125.wav](../../out/findings/F35/clips/032109-api-125.wav) |
| N-14 | en-IN | Your visit is on 05/01/26. | none | Your visit is on zero five by zero one by twenty six | [032109-api-126.wav](../../out/findings/F35/clips/032109-api-126.wav) |
| N-14 | en-IN | Your visit is on 5.1.26. | none | Your visit is on five point one point two six | [032109-api-127.wav](../../out/findings/F35/clips/032109-api-127.wav) |
| N-14 | en-IN | Your visit is on 5 January 2026. | none | Your visit is on fifth January twenty twenty six. | [032109-api-128.wav](../../out/findings/F35/clips/032109-api-128.wav) |
| N-15 | hi-IN | आपकी तारीख 05.01.2026 है। | none | आपकी तारीख़ पाँच जनवरी दो हज़ार छब्बीस है। | [032109-api-129.wav](../../out/findings/F35/clips/032109-api-129.wav) |
| N-15 | hi-IN | आपकी तारीख 5-1-2026 है। | none | आपकी तारीख़ पाँच जनवरी दो हज़ार छब्बीस है। | [032109-api-130.wav](../../out/findings/F35/clips/032109-api-130.wav) |
| N-15 | hi-IN | आपकी तारीख 2026-01-05 है। | none | आपकी तारीख़ पाँच जनवरी दो हज़ार छब्बीस है। | [032109-api-131.wav](../../out/findings/F35/clips/032109-api-131.wav) |
| N-15 | hi-IN | आपकी तारीख 05/01/26 है। | none | आपकी तारीख़ शून्य पाँच बाय शून्य एक बाय छब्बीस है। | [032109-api-132.wav](../../out/findings/F35/clips/032109-api-132.wav) |
| N-15 | hi-IN | आपकी तारीख 5.1.26 है। | none | आपकी तारीख़ पाँच पॉइंट एक पॉइंट दो छह है। | [032109-api-133.wav](../../out/findings/F35/clips/032109-api-133.wav) |
| N-15 | hi-IN | आपकी तारीख 5 जनवरी 2026 है। | none | आपकी तारीख़ पाँच जनवरी दो हज़ार छब्बीस है। | [032109-api-134.wav](../../out/findings/F35/clips/032109-api-134.wav) |
| N-16 | ta-IN | உங்கள் தேதி 05.01.2026. | none | உங்கள் தேதி ஜனவரி ஐந்து இரண்டாயிரத்து இருபத்தி ஆறு | [032109-api-135.wav](../../out/findings/F35/clips/032109-api-135.wav) |
| N-16 | ta-IN | உங்கள் தேதி 5-1-2026. | none | உங்கள் தேதி ஜானுவரி ஐந்து இரண்டாயிரத்தி இருபத்து ஆறு | [032109-api-136.wav](../../out/findings/F35/clips/032109-api-136.wav) |
| N-16 | ta-IN | உங்கள் தேதி 2026-01-05. | none | உங்கள் தேதி ஜனவரி ஐந்து இரண்டாயிரத்து இருபத்தி ஆறு | [032109-api-137.wav](../../out/findings/F35/clips/032109-api-137.wav) |
| N-16 | ta-IN | உங்கள் தேதி 05/01/26. | none | உங்கள் தேதி பூஜ்ஜியம் ஐந்து பூஜ்ஜியம் ஒன்று பை இருபத்து ஆறு | [032109-api-138.wav](../../out/findings/F35/clips/032109-api-138.wav) |
| N-16 | ta-IN | உங்கள் தேதி 5.1.26. | none | உங்கள் தேதி ஐந்து பாயிண்ட் ஒன்று பாயிண்ட் இரண்டு ஆறு | [032109-api-139.wav](../../out/findings/F35/clips/032109-api-139.wav) |
| N-16 | ta-IN | உங்கள் தேதி 5 ஜனவரி 2026. | none | உங்கள் தேதி ஜனவரி ஐந்து இரண்டாயிரத்தி இருபத்து ஆறு | [032109-api-140.wav](../../out/findings/F35/clips/032109-api-140.wav) |
| N-17 | te-IN | మీ తేదీ 05.01.2026. | none | మీ తేదీ జాన్వరి ఐదు రెండువేల ఇరవై ఆరు | [032109-api-141.wav](../../out/findings/F35/clips/032109-api-141.wav) |
| N-17 | te-IN | మీ తేదీ 5-1-2026. | none | మీ తేదీ జాన్వరి ఐదు రెండువేల ఇరవై ఆరు | [032109-api-142.wav](../../out/findings/F35/clips/032109-api-142.wav) |
| N-17 | te-IN | మీ తేదీ 2026-01-05. | none | మీ తేదీ జనవరి ఐదు రెండు వేల ఇరవై ఆరు | [032109-api-143.wav](../../out/findings/F35/clips/032109-api-143.wav) |
| N-17 | te-IN | మీ తేదీ 05/01/26. | none | మీ తేదీ సున్నా ఐదు బై సున్నా ఒకటి బై ఇరవై ఆరు | [032109-api-144.wav](../../out/findings/F35/clips/032109-api-144.wav) |
| N-17 | te-IN | మీ తేదీ 5.1.26. | none | మీ తేదీ ఐదు పాయింట్ ఒకటి పాయింట్ రెండు ఆరు | [032109-api-145.wav](../../out/findings/F35/clips/032109-api-145.wav) |
| N-17 | te-IN | మీ తేదీ 5 జనవరి 2026. | none | మీ తేదీ జనవరి ఐదు రెండు వేల ఇరవై ఆరు | [032109-api-146.wav](../../out/findings/F35/clips/032109-api-146.wav) |
| N-18 | bn-IN | আপনার তারিখ 05.01.2026। | none | আপনার তারিখ পাঁচ জানুয়ারি দুই হাজার ছাব্বিশ | [032109-api-147.wav](../../out/findings/F35/clips/032109-api-147.wav) |
| N-18 | bn-IN | আপনার তারিখ 5-1-2026। | none | আপনার তারিখ পাঁচ জানুয়ারি দুই হাজার ছাব্বিশ | [032109-api-148.wav](../../out/findings/F35/clips/032109-api-148.wav) |
| N-18 | bn-IN | আপনার তারিখ 2026-01-05। | none | আপনার তারিখ পাঁচ জানুয়ারি দুই হাজার ছাব্বিশ | [032109-api-149.wav](../../out/findings/F35/clips/032109-api-149.wav) |
| N-18 | bn-IN | আপনার তারিখ 05/01/26। | none | আপনার তারিখ শূন্য পাঁচ বাই শূন্য এক বাই ছাব্বিশ | [032109-api-150.wav](../../out/findings/F35/clips/032109-api-150.wav) |
| N-18 | bn-IN | আপনার তারিখ 5.1.26। | none | আপনার তারিখ পাঁচ পয়েন্ট এক পয়েন্ট দুই ছয় | [032109-api-151.wav](../../out/findings/F35/clips/032109-api-151.wav) |
| N-18 | bn-IN | আপনার তারিখ 5 জানুয়ারি 2026। | none | আপনার তারিখ পাঁচ জানুয়ারি দুই হাজার ছাব্বিশ | [032109-api-152.wav](../../out/findings/F35/clips/032109-api-152.wav) |

## F36. A full hour with a local ending is said as ten zero

**Severity: High.** Bengali '10:00টায়', Telugu '10:00కి', Kannada, Malayalam and Marathi say the zero minutes as 'zero'. Two voices.

Source runs: `skill-1798494669292-1` (2026-12-29-032109-api-live). Every request and reply: [F36/evidence.json](F36/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-19 | bn-IN | দোকান 10:00টায় খোলে। | none | দোকান দশ শূন্যটায় খোলে | [032109-api-153.wav](../../out/findings/F36/clips/032109-api-153.wav) |
| N-19 | bn-IN | রাত 12:00টার পরে আসবেন না। | none | রাত বারো শূন্যটার পরে আসবেন না | [032109-api-154.wav](../../out/findings/F36/clips/032109-api-154.wav) |
| N-19 | bn-IN | ট্রেন 6:00টায়। | none | ট্রেন ছয় শূন্যটায়। | [032109-api-155.wav](../../out/findings/F36/clips/032109-api-155.wav) |
| N-19 | bn-IN | দোকান 10:00টায় খোলে। | none | দোকান দশ শূন্যটায় খোলে | [032109-api-156.wav](../../out/findings/F36/clips/032109-api-156.wav) |
| N-19 | bn-IN | রাত 12:00টার পরে আসবেন না। | none | রাত বারো শূন্যটার পরে আসবেন না | [032109-api-157.wav](../../out/findings/F36/clips/032109-api-157.wav) |
| N-19 | bn-IN | ট্রেন 6:00টায়। | none | ট্রেন ছয় শূন্যটায়। | [032109-api-158.wav](../../out/findings/F36/clips/032109-api-158.wav) |
| N-20 | te-IN | షాపు 10:00కి తెరుస్తారు. | none | షాపు పది సున్నాకి తెరుస్తారు | [032109-api-165.wav](../../out/findings/F36/clips/032109-api-165.wav) |
| N-20 | te-IN | రైలు 6:00కి వస్తుంది. | none | రైలు ఆరు సున్నాకి వస్తుంది | [032109-api-166.wav](../../out/findings/F36/clips/032109-api-166.wav) |
| N-20 | te-IN | 9:00కి రండి. | none | తొమ్మిది సున్నాకి రండి | [032109-api-167.wav](../../out/findings/F36/clips/032109-api-167.wav) |
| N-20 | te-IN | షాపు 10:00కి తెరుస్తారు. | none | షాపు పది సున్నాకి తెరుస్తారు | [032109-api-168.wav](../../out/findings/F36/clips/032109-api-168.wav) |
| N-20 | te-IN | రైలు 6:00కి వస్తుంది. | none | రైలు ఆరు సున్నాకి వస్తుంది | [032109-api-169.wav](../../out/findings/F36/clips/032109-api-169.wav) |
| N-20 | te-IN | 9:00కి రండి. | none | తొమ్మిది సున్నాకి రండి | [032109-api-170.wav](../../out/findings/F36/clips/032109-api-170.wav) |
| N-21 | kn-IN | ಅಂಗಡಿ 10:00ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ. | none | ಅಂಗಡಿ ಹತ್ತು ಸೊನ್ನೆಗೆ ತೆರೆಯುತ್ತದೆ | [032109-api-177.wav](../../out/findings/F36/clips/032109-api-177.wav) |
| N-21 | kn-IN | ರೈಲು 6:00ಕ್ಕೆ ಬರುತ್ತದೆ. | none | ರೈಲು ಆರು ಸೊನ್ನೆಗೆ ಬರುತ್ತದೆ | [032109-api-178.wav](../../out/findings/F36/clips/032109-api-178.wav) |
| N-21 | kn-IN | 9:00ಕ್ಕೆ ಬನ್ನಿ. | none | ಒಂಬತ್ತು ಸೊನ್ನೆಗೆ ಬನ್ನಿ | [032109-api-179.wav](../../out/findings/F36/clips/032109-api-179.wav) |
| N-21 | kn-IN | ಅಂಗಡಿ 10:00ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ. | none | ಅಂಗಡಿ ಹತ್ತು ಸೊನ್ನೆಗೆ ತೆರೆಯುತ್ತದೆ | [032109-api-180.wav](../../out/findings/F36/clips/032109-api-180.wav) |
| N-21 | kn-IN | ರೈಲು 6:00ಕ್ಕೆ ಬರುತ್ತದೆ. | none | ರೈಲು ಆರು ಸೊನ್ನೆಗೆ ಬರುತ್ತದೆ | [032109-api-181.wav](../../out/findings/F36/clips/032109-api-181.wav) |
| N-21 | kn-IN | 9:00ಕ್ಕೆ ಬನ್ನಿ. | none | ಒಂಬತ್ತು ಸೊನ್ನೆಗೆ ಬನ್ನಿ | [032109-api-182.wav](../../out/findings/F36/clips/032109-api-182.wav) |
| N-22 | ml-IN | കട 10:00ന് തുറക്കും. | none | കട പത്ത് പൂജ്യംന് തുറക്കും | [032109-api-183.wav](../../out/findings/F36/clips/032109-api-183.wav) |
| N-22 | ml-IN | ട്രെയിൻ 6:00ന് വരും. | none | ട്രെയിൻ ആറ് പൂജ്യംന് വരും | [032109-api-184.wav](../../out/findings/F36/clips/032109-api-184.wav) |
| N-22 | ml-IN | 9:00ന് വരൂ. | none | ഒമ്പത് പൂജ്യത്തിന് വരൂ | [032109-api-185.wav](../../out/findings/F36/clips/032109-api-185.wav) |
| N-22 | ml-IN | കട 10:00ന് തുറക്കും. | none | കട പത്ത് പൂജ്യംന് തുറക്കും | [032109-api-186.wav](../../out/findings/F36/clips/032109-api-186.wav) |
| N-22 | ml-IN | ട്രെയിൻ 6:00ന് വരും. | none | ട്രെയിൻ ആറ് പൂജ്യംന് വരും | [032109-api-187.wav](../../out/findings/F36/clips/032109-api-187.wav) |
| N-22 | ml-IN | 9:00ന് വരൂ. | none | ഒമ്പത് പൂജ്യംന് വരൂ | [032109-api-188.wav](../../out/findings/F36/clips/032109-api-188.wav) |
| N-23 | mr-IN | दुकान 10:00ला उघडते. | none | दुकान दहा शून्यला उघडते | [032109-api-195.wav](../../out/findings/F36/clips/032109-api-195.wav) |
| N-23 | mr-IN | गाडी 6:00ला येते. | none | गाडी सहा शून्याला येते | [032109-api-196.wav](../../out/findings/F36/clips/032109-api-196.wav) |
| N-23 | mr-IN | 9:00ला या. | none | नऊ शून्यला या | [032109-api-197.wav](../../out/findings/F36/clips/032109-api-197.wav) |
| N-23 | mr-IN | दुकान 10:00ला उघडते. | none | दुकान दहा शून्यला उघडते | [032109-api-198.wav](../../out/findings/F36/clips/032109-api-198.wav) |
| N-23 | mr-IN | गाडी 6:00ला येते. | none | गाडी सहा शून्यला येते | [032109-api-199.wav](../../out/findings/F36/clips/032109-api-199.wav) |
| N-23 | mr-IN | 9:00ला या. | none | नऊ शून्यला या | [032109-api-200.wav](../../out/findings/F36/clips/032109-api-200.wav) |

## F37. 30s is said as three zeros

**Severity: High.** 'Hold your breath for 30s' is said as 'for three zeros', '5m 20s' as 'five M two zeros', 'in her 20s' as 'in her two zeros'. English, two voices, repeated.

Source runs: `skill-1798494258601-1` (2026-12-29-031418-api-live), `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798493267618-1` (2026-12-29-025747-api-live), `skill-1798493923853-1` (2026-12-29-030843-api-live). Every request and reply: [F37/evidence.json](F37/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-10 | en-IN | Hold your breath for 30s now. | none | Hold your breath for three zeros now. | [031418-api-73.wav](../../out/findings/F37/clips/031418-api-73.wav) |
| N-10 | en-IN | Press the wound for 5m 20s. | none | Press the wound for five M two zero S | [031418-api-74.wav](../../out/findings/F37/clips/031418-api-74.wav) |
| N-10 | en-IN | The bus leaves in 2h 15m. | none | The bus leaves in two h one five m | [031418-api-75.wav](../../out/findings/F37/clips/031418-api-75.wav) |
| N-10 | en-IN | Hold your breath for 30s now. | none | Hold your breath for three zeros now. | [031418-api-76.wav](../../out/findings/F37/clips/031418-api-76.wav) |
| N-10 | en-IN | Press the wound for 5m 20s. | none | Press the wound for five m two zero's | [031418-api-77.wav](../../out/findings/F37/clips/031418-api-77.wav) |
| N-10 | en-IN | The bus leaves in 2h 15m. | none | The bus leaves in two H one five M. | [031418-api-78.wav](../../out/findings/F37/clips/031418-api-78.wav) |
| N-25 | en-IN | She is in her 20s. | none | She is in her two zeros. | [032109-api-213.wav](../../out/findings/F37/clips/032109-api-213.wav) |
| N-25 | en-IN | He is in his 30s now. | none | He is in his three zeros now. | [032109-api-214.wav](../../out/findings/F37/clips/032109-api-214.wav) |
| N-25 | en-IN | They are in their 50s. | none | They are in their fifties. | [032109-api-215.wav](../../out/findings/F37/clips/032109-api-215.wav) |
| N-25 | en-IN | She is in her 20s. | none | She is in her two zeros | [032109-api-216.wav](../../out/findings/F37/clips/032109-api-216.wav) |
| N-25 | en-IN | He is in his 30s now. | none | He is in his three zeros now. | [032109-api-217.wav](../../out/findings/F37/clips/032109-api-217.wav) |
| N-25 | en-IN | They are in their 50s. | none | They are in their fifties. | [032109-api-218.wav](../../out/findings/F37/clips/032109-api-218.wav) |
| N-11 | en-IN | The flight takes 1h 45m. | none | The flight takes one h four five m | [025747-api-79.wav](../../out/findings/F37/clips/025747-api-79.wav) |
| N-11 | en-IN | Boil the egg for 7m 30s. | none | Boil the egg for seven min three zero's | [025747-api-80.wav](../../out/findings/F37/clips/025747-api-80.wav) |
| N-11 | en-IN | The surgery took 2h 5m. | none | The surgery took two hours five M. | [025747-api-81.wav](../../out/findings/F37/clips/025747-api-81.wav) |
| N-11 | en-IN | Your talk time was 0h 3m 20s. | none | Your talk time was zero h three m two zero's | [025747-api-82.wav](../../out/findings/F37/clips/025747-api-82.wav) |
| N-11 | en-IN | The flight takes 1 hour 45 minutes. | none | The flight takes one hour forty five minutes. | [025747-api-83.wav](../../out/findings/F37/clips/025747-api-83.wav) |
| N-11 | en-IN | Boil the egg for 7 minutes 30 seconds. | none | Boil the egg for seven minutes thirty seconds. | [025747-api-84.wav](../../out/findings/F37/clips/025747-api-84.wav) |
| N-22 | en-IN | He was born in the 1990s. | none | He was born in the nineteen nineties. | [030843-api-111.wav](../../out/findings/F37/clips/030843-api-111.wav) |
| N-22 | en-IN | It is a song from the 90s. | none | It is a song from the nineties. | [030843-api-112.wav](../../out/findings/F37/clips/030843-api-112.wav) |
| N-22 | en-IN | She is in her 20s. | none | She is in her two zeros | [030843-api-113.wav](../../out/findings/F37/clips/030843-api-113.wav) |
| N-22 | en-IN | The 80's were fun. | none | The eighties were fun. | [030843-api-114.wav](../../out/findings/F37/clips/030843-api-114.wav) |
| N-22 | en-IN | He was born in the nineteen nineties. | none | He was born in the nineteen nineties. | [030843-api-115.wav](../../out/findings/F37/clips/030843-api-115.wav) |

## F38. Short weekdays become other words

**Severity: High.** Hindi 'Thu को आइए' is heard as 'थूको आइए' (spit). Wed, Tue and Sat are also said as made-up words or as another word, in en, hi, ta, te, bn.

Source runs: `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798494258601-1` (2026-12-29-031418-api-live), `skill-1798493923853-1` (2026-12-29-030843-api-live). Every request and reply: [F38/evidence.json](F38/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | hi-IN | Thu को आइए। | none | टू को आइए। | [032109-api-1.wav](../../out/findings/F38/clips/032109-api-1.wav) |
| N-1 | hi-IN | डॉक्टर Thu को मिलेंगे। | none | डॉक्टर थू को मिलेंगे। | [032109-api-2.wav](../../out/findings/F38/clips/032109-api-2.wav) |
| N-1 | hi-IN | Tue को छुट्टी है। | none | रीटी को छुट्टी है। | [032109-api-3.wav](../../out/findings/F38/clips/032109-api-3.wav) |
| N-1 | hi-IN | Thu को आइए। | none | तू को आइए | [032109-api-4.wav](../../out/findings/F38/clips/032109-api-4.wav) |
| N-1 | hi-IN | डॉक्टर Thu को मिलेंगे। | none | डॉक्टर थू को मिलेंगे। | [032109-api-5.wav](../../out/findings/F38/clips/032109-api-5.wav) |
| N-1 | hi-IN | Tue को छुट्टी है। | none | इति को छुट्टी है | [032109-api-6.wav](../../out/findings/F38/clips/032109-api-6.wav) |
| N-2 | hi-IN | 3 Mar को आएं। | none | तीन मार्च को आएं। | [032109-api-13.wav](../../out/findings/F38/clips/032109-api-13.wav) |
| N-2 | hi-IN | Mar में भुगतान करें। | none | मार में भुगतान करें। | [032109-api-14.wav](../../out/findings/F38/clips/032109-api-14.wav) |
| N-2 | hi-IN | 5 Sep तक दें। | none | पाँच सेप्टेम्बर तक दें | [032109-api-15.wav](../../out/findings/F38/clips/032109-api-15.wav) |
| N-2 | hi-IN | 3 Mar को आएं। | none | तीन मार्च को आएं | [032109-api-16.wav](../../out/findings/F38/clips/032109-api-16.wav) |
| N-2 | hi-IN | Mar में भुगतान करें। | none | मार में भुगतान करें। | [032109-api-17.wav](../../out/findings/F38/clips/032109-api-17.wav) |
| N-2 | hi-IN | 5 Sep तक दें। | none | पाँच सेप्टेम्बर तक दें | [032109-api-18.wav](../../out/findings/F38/clips/032109-api-18.wav) |
| N-13 | en-IN | Your visit is on Wed, 6 January. | none | Your visit is on wed sixth January. | [031418-api-109.wav](../../out/findings/F38/clips/031418-api-109.wav) |
| N-13 | en-IN | Come on Thu, 7 January. | none | Come on, Thoo seven january | [031418-api-110.wav](../../out/findings/F38/clips/031418-api-110.wav) |
| N-13 | en-IN | The test is on Tue, 5 January. | none | The test is on I M E E fifth January. | [031418-api-111.wav](../../out/findings/F38/clips/031418-api-111.wav) |
| N-13 | en-IN | Your visit is on Wed, 6 January. | none | Your visit is on wed sixth january | [031418-api-112.wav](../../out/findings/F38/clips/031418-api-112.wav) |
| N-13 | en-IN | Come on Thu, 7 January. | none | Come on to seventh January | [031418-api-113.wav](../../out/findings/F38/clips/031418-api-113.wav) |
| N-13 | en-IN | The test is on Tue, 5 January. | none | The test is on, anew, fifth January. | [031418-api-114.wav](../../out/findings/F38/clips/031418-api-114.wav) |
| N-12 | hi-IN | क्लिनिक Wed को बंद है। | none | क्लिनिक वेडको बंद है। | [030843-api-67.wav](../../out/findings/F38/clips/030843-api-67.wav) |
| N-12 | hi-IN | Thu को आइए। | none | थूको, आइए। | [030843-api-68.wav](../../out/findings/F38/clips/030843-api-68.wav) |
| N-12 | hi-IN | Tue और Sat को छुट्टी है। | none | रीटी और सात को छुट्टी है। | [030843-api-69.wav](../../out/findings/F38/clips/030843-api-69.wav) |
| N-12 | hi-IN | Sun को आराम करें। | none | सन को आराम करें। | [030843-api-70.wav](../../out/findings/F38/clips/030843-api-70.wav) |
| N-13 | ta-IN | Wed அன்று விடுமுறை. | none | வெட் அன்று விடுமுறை | [030843-api-71.wav](../../out/findings/F38/clips/030843-api-71.wav) |
| N-13 | ta-IN | Thu அன்று வாருங்கள். | none | து அன்று வாருங்கள் | [030843-api-72.wav](../../out/findings/F38/clips/030843-api-72.wav) |
| N-13 | ta-IN | Tue மற்றும் Sat விடுமுறை. | none | ரீதிக் மற்றும் சத் விடுமுறை | [030843-api-73.wav](../../out/findings/F38/clips/030843-api-73.wav) |
| N-13 | ta-IN | Sun அன்று ஓய்வு. | none | சன் அன்று ஓய்வு | [030843-api-74.wav](../../out/findings/F38/clips/030843-api-74.wav) |
| N-14 | te-IN | Wed నాడు సెలవు. | none | వీడ్నాడు సెలవు | [030843-api-75.wav](../../out/findings/F38/clips/030843-api-75.wav) |
| N-14 | te-IN | Thu నాడు రండి. | none | తూ నాడు రండి | [030843-api-76.wav](../../out/findings/F38/clips/030843-api-76.wav) |
| N-14 | te-IN | Tue మరియు Sat సెలవు. | none | ట్రీటీ మరియు సాట్ సెలవు | [030843-api-77.wav](../../out/findings/F38/clips/030843-api-77.wav) |
| N-14 | te-IN | Sun నాడు విశ్రాంతి. | none | సన్నుడు విశ్రాంతి | [030843-api-78.wav](../../out/findings/F38/clips/030843-api-78.wav) |
| N-15 | bn-IN | Wed ছুটি আছে। | none | ওয়েট ছুটি আছে। | [030843-api-79.wav](../../out/findings/F38/clips/030843-api-79.wav) |
| N-15 | bn-IN | Thu আসুন। | none | থু আসুন | [030843-api-80.wav](../../out/findings/F38/clips/030843-api-80.wav) |
| N-15 | bn-IN | Tue আর Sat ছুটি। | none | কোটি আর শত ছুটি | [030843-api-81.wav](../../out/findings/F38/clips/030843-api-81.wav) |
| N-15 | bn-IN | Sun বিশ্রাম নিন। | none | সন, বিশ্রাম নিন। | [030843-api-82.wav](../../out/findings/F38/clips/030843-api-82.wav) |
| N-16 | en-IN | The clinic is closed on Wed. | none | The clinic is closed on wed. | [030843-api-83.wav](../../out/findings/F38/clips/030843-api-83.wav) |
| N-16 | en-IN | Come on Thu at noon. | none | Come on, Thoo, at noon. | [030843-api-84.wav](../../out/findings/F38/clips/030843-api-84.wav) |
| N-16 | en-IN | Class is on Tue and Fri. | none | Class is on, Nime and Fry. | [030843-api-85.wav](../../out/findings/F38/clips/030843-api-85.wav) |
| N-16 | en-IN | We rest on Sun. | none | We rest on Sun. | [030843-api-86.wav](../../out/findings/F38/clips/030843-api-86.wav) |
| N-16 | en-IN | Mon is a holiday. | none | Mon is a holiday. | [030843-api-87.wav](../../out/findings/F38/clips/030843-api-87.wav) |

## F39. Signs for about, degrees and others are silent

**Severity: High.** '~10 ml' and '≈500' lose 'about', '90°' and '102°' lose 'degrees', '5‰', full-width '15％', '₨500', '§', 'Ⅻ' and '5′6″' lose the sign. '102 डिग्री' and '15%' are correct.

Source runs: `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798494727062-1` (2026-12-29-032207-api-live), `skill-1798493926655-1` (2026-12-29-030846-api-live). Every request and reply: [F39/evidence.json](F39/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-3 | en-IN | Turn the valve 90° now. | none | Turn the valve ninety now. | [032109-api-25.wav](../../out/findings/F39/clips/032109-api-25.wav) |
| N-3 | en-IN | Her fever is 102° today. | none | Her fever is one hundred and two today. | [032109-api-26.wav](../../out/findings/F39/clips/032109-api-26.wav) |
| N-3 | en-IN | Bend the knee 45° only. | none | Bend the knee forty five only | [032109-api-27.wav](../../out/findings/F39/clips/032109-api-27.wav) |
| N-3 | en-IN | Turn the valve 90° now. | none | Turn the valve ninety now. | [032109-api-28.wav](../../out/findings/F39/clips/032109-api-28.wav) |
| N-3 | en-IN | Her fever is 102° today. | none | Her fever is one hundred and two today. | [032109-api-29.wav](../../out/findings/F39/clips/032109-api-29.wav) |
| N-3 | en-IN | Bend the knee 45° only. | none | Bend the knee forty-five only. | [032109-api-30.wav](../../out/findings/F39/clips/032109-api-30.wav) |
| N-4 | en-IN | Give ~10 ml of syrup. | none | Give ten milliliter of syrup. | [032109-api-31.wav](../../out/findings/F39/clips/032109-api-31.wav) |
| N-4 | en-IN | The delay is ~2 hours. | none | The delay is two hours. | [032109-api-32.wav](../../out/findings/F39/clips/032109-api-32.wav) |
| N-4 | en-IN | We lost ~30 people. | none | We lost thirty people. | [032109-api-33.wav](../../out/findings/F39/clips/032109-api-33.wav) |
| N-4 | en-IN | Give ~10 ml of syrup. | none | Give ten milliliter of syrup. | [032109-api-34.wav](../../out/findings/F39/clips/032109-api-34.wav) |
| N-4 | en-IN | The delay is ~2 hours. | none | The delay is two hours. | [032109-api-35.wav](../../out/findings/F39/clips/032109-api-35.wav) |
| N-4 | en-IN | We lost ~30 people. | none | We lost thirty people. | [032109-api-36.wav](../../out/findings/F39/clips/032109-api-36.wav) |
| N-7 | en-IN | Pay ₨500 now. | none | Pay five hundred now | [032109-api-61.wav](../../out/findings/F39/clips/032109-api-61.wav) |
| N-7 | en-IN | Token № 7, please. | none | Term seven please | [032109-api-62.wav](../../out/findings/F39/clips/032109-api-62.wav) |
| N-7 | en-IN | The rate is 5‰. | none | The rate is five | [032109-api-63.wav](../../out/findings/F39/clips/032109-api-63.wav) |
| N-7 | en-IN | Get 15％ off today. | none | Get fifteen off today. | [032109-api-64.wav](../../out/findings/F39/clips/032109-api-64.wav) |
| N-7 | en-IN | She is in class Ⅻ. | none | She is in class. | [032109-api-65.wav](../../out/findings/F39/clips/032109-api-65.wav) |
| N-7 | en-IN | Get 15% off today. | none | Get fifteen percent off today. | [032109-api-66.wav](../../out/findings/F39/clips/032109-api-66.wav) |
| N-8 | en-IN | The cost is ≈500 rupees. | none | The cost is five hundred rupees | [032109-api-73.wav](../../out/findings/F39/clips/032109-api-73.wav) |
| N-8 | en-IN | Data is ∞ this month. | none | Data is infinity this month. | [032109-api-74.wav](../../out/findings/F39/clips/032109-api-74.wav) |
| N-8 | en-IN | Ward ♀ is on the left. | none | Ward is on the left. | [032109-api-75.wav](../../out/findings/F39/clips/032109-api-75.wav) |
| N-8 | en-IN | Read § 5 first. | none | Read five first | [032109-api-76.wav](../../out/findings/F39/clips/032109-api-76.wav) |
| N-8 | en-IN | It is ≠ 5. | none | It is not equal to five | [032109-api-77.wav](../../out/findings/F39/clips/032109-api-77.wav) |
| N-8 | en-IN | The cost is about 500 rupees. | none | The cost is about five hundred rupees | [032109-api-78.wav](../../out/findings/F39/clips/032109-api-78.wav) |
| N-9 | hi-IN | 5㎎ दवा लें। | none | पाँच दवा लें | [032109-api-79.wav](../../out/findings/F39/clips/032109-api-79.wav) |
| N-9 | hi-IN | 10㎖ सिरप दें। | none | दिस सिरप दें। | [032109-api-80.wav](../../out/findings/F39/clips/032109-api-80.wav) |
| N-9 | hi-IN | बुखार 102° है। | none | बुखार एक सौ दो है। | [032109-api-81.wav](../../out/findings/F39/clips/032109-api-81.wav) |
| N-9 | hi-IN | वाल्व 90° घुमाएं। | none | वॉल्व नब्बे घुमाएँ। | [032109-api-82.wav](../../out/findings/F39/clips/032109-api-82.wav) |
| N-9 | hi-IN | करीब ~10 मिनट लगेंगे। | none | करीब दस मिनट लगेंगे | [032109-api-83.wav](../../out/findings/F39/clips/032109-api-83.wav) |
| N-9 | hi-IN | बुखार 102 डिग्री है। | none | बुखार एक सौ दो डिग्री है। | [032109-api-84.wav](../../out/findings/F39/clips/032109-api-84.wav) |
| N-10 | ta-IN | 5㎎ மருந்து எடுக்கவும். | none | ஐந்து மருந்து எடுக்கவும் | [032109-api-85.wav](../../out/findings/F39/clips/032109-api-85.wav) |
| N-10 | ta-IN | 10㎖ சிரப் கொடுக்கவும். | none | பத்து சிரப் கொடுக்கவும் | [032109-api-86.wav](../../out/findings/F39/clips/032109-api-86.wav) |
| N-10 | ta-IN | காய்ச்சல் 102° உள்ளது. | none | காய்ச்சல் நூற்றி இரண்டு உள்ளது | [032109-api-87.wav](../../out/findings/F39/clips/032109-api-87.wav) |
| N-10 | ta-IN | 100 m தூரம் நடக்கவும். | none | நூறு மீட்டர் தூரம் நடக்கவும் | [032109-api-88.wav](../../out/findings/F39/clips/032109-api-88.wav) |
| N-10 | ta-IN | வால்வை 90° திருப்பவும். | none | வால்வை தொண்ணூறு திருப்பவும் | [032109-api-89.wav](../../out/findings/F39/clips/032109-api-89.wav) |
| N-10 | ta-IN | காய்ச்சல் 102 டிகிரி உள்ளது. | none | காய்ச்சல் நூற்று இரண்டு டிகிரி உள்ளது | [032109-api-90.wav](../../out/findings/F39/clips/032109-api-90.wav) |
| N-21 | en-IN | He is 5'6" tall. | none | He is five feet six inches tall. | [032207-api-149.wav](../../out/findings/F39/clips/032207-api-149.wav) |
| N-21 | en-IN | The gate is 6' high. | none | The gate is six high. | [032207-api-150.wav](../../out/findings/F39/clips/032207-api-150.wav) |
| N-21 | en-IN | Buy a 32" TV. | none | By a thirty two T V | [032207-api-151.wav](../../out/findings/F39/clips/032207-api-151.wav) |
| N-21 | en-IN | He is 5′6″ tall. | none | He is five six tall. | [032207-api-152.wav](../../out/findings/F39/clips/032207-api-152.wav) |
| N-21 | en-IN | He is 5 feet 6 inches tall. | none | He is five feet six inches tall. | [032207-api-153.wav](../../out/findings/F39/clips/032207-api-153.wav) |
| N-23 | hi-IN | 24x7 सेवा चालू है। | none | टू फोर एक्स सेवन सेवा चालू है। | [030846-api-104.wav](../../out/findings/F39/clips/030846-api-104.wav) |
| N-23 | hi-IN | B2B ग्राहक आए हैं। | none | बी टू बी ग्राहक आए हैं। | [030846-api-105.wav](../../out/findings/F39/clips/030846-api-105.wav) |
| N-23 | hi-IN | 50+ लोग आए। | none | पचास प्लस लोग आए। | [030846-api-106.wav](../../out/findings/F39/clips/030846-api-106.wav) |
| N-23 | hi-IN | ~5 km दूर है। | none | पाँच किलोमीटर दूर है। | [030846-api-107.wav](../../out/findings/F39/clips/030846-api-107.wav) |
| N-23 | hi-IN | 40° गर्मी है। | none | चालीस गर्मी है। | [030846-api-108.wav](../../out/findings/F39/clips/030846-api-108.wav) |
| N-24 | ta-IN | 24x7 சேவை உண்டு. | none | டூ ஃபோர் எக்ஸ் செவன் சேவை உண்டு | [030846-api-109.wav](../../out/findings/F39/clips/030846-api-109.wav) |
| N-24 | ta-IN | 50+ பேர் வந்தனர். | none | ஐம்பது பிளஸ் பேர் வந்தனர் | [030846-api-110.wav](../../out/findings/F39/clips/030846-api-110.wav) |
| N-24 | ta-IN | ~5 km தொலைவு. | none | ஐந்து கிலோமீட்டர் தொலைவு | [030846-api-111.wav](../../out/findings/F39/clips/030846-api-111.wav) |
| N-24 | ta-IN | 40° வெப்பம். | none | நாற்பது வெப்பம் | [030846-api-112.wav](../../out/findings/F39/clips/030846-api-112.wav) |
| N-24 | ta-IN | ₹90/kg விலை. | none | தொண்ணூறு ருபீஸ் பை கேஜி விலை | [030846-api-113.wav](../../out/findings/F39/clips/030846-api-113.wav) |
| N-25 | te-IN | 24x7 సేవ ఉంది. | none | టూ ఫోర్ ఎక్స్ సెవెన్ సేవ ఉంది | [030846-api-114.wav](../../out/findings/F39/clips/030846-api-114.wav) |
| N-25 | te-IN | 50+ మంది వచ్చారు. | none | యాభై ప్లస్ మంది వచ్చారు | [030846-api-115.wav](../../out/findings/F39/clips/030846-api-115.wav) |
| N-25 | te-IN | ~5 km దూరం. | none | ఐదు కిలోమీటర్ దూరం | [030846-api-116.wav](../../out/findings/F39/clips/030846-api-116.wav) |
| N-25 | te-IN | 40° వేడి. | none | నలభై వేడి | [030846-api-117.wav](../../out/findings/F39/clips/030846-api-117.wav) |
| N-25 | te-IN | ₹90/kg ధర. | none | తొంభై రుపీస్ బై కేజీ ధర | [030846-api-118.wav](../../out/findings/F39/clips/030846-api-118.wav) |
| N-26 | mr-IN | 24x7 सेवा आहे. | none | टू फोर एक्स सेव्हन सेवा आहे | [030846-api-119.wav](../../out/findings/F39/clips/030846-api-119.wav) |
| N-26 | mr-IN | 50+ लोक आले. | none | पन्नास प्लस लोक आले | [030846-api-120.wav](../../out/findings/F39/clips/030846-api-120.wav) |
| N-26 | mr-IN | ~5 km दूर आहे. | none | पाच किलोमीटर दूर आहे | [030846-api-121.wav](../../out/findings/F39/clips/030846-api-121.wav) |
| N-26 | mr-IN | 40° तापमान आहे. | none | चाळीस तापमान आहे | [030846-api-122.wav](../../out/findings/F39/clips/030846-api-122.wav) |
| N-26 | mr-IN | ₹90/kg भाव आहे. | none | नव्वद रुपीज बाय के जी भाव आहे | [030846-api-123.wav](../../out/findings/F39/clips/030846-api-123.wav) |

## F40. NOT in capitals is spelled out in Hindi

**Severity: High.** 'यह पानी NOT safe है' is said as 'N O T safe'. NO is spelled too. Two voices, repeated.

Source runs: `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798493926655-1` (2026-12-29-030846-api-live). Every request and reply: [F40/evidence.json](F40/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-27 | hi-IN | यह पानी NOT safe है। | none | ये पानी एन ओ टी सेफ है। | [032109-api-237.wav](../../out/findings/F40/clips/032109-api-237.wav) |
| N-27 | hi-IN | यहाँ NO entry है। | none | यहाँ एनो एंट्री है। | [032109-api-238.wav](../../out/findings/F40/clips/032109-api-238.wav) |
| N-27 | hi-IN | यह दवा NOT for बच्चे है। | none | ये दवा एन ओ टी फॉर बच्चे है। | [032109-api-239.wav](../../out/findings/F40/clips/032109-api-239.wav) |
| N-27 | hi-IN | यह पानी NOT safe है। | none | यह पानी एन ओ टी सेफ है। | [032109-api-240.wav](../../out/findings/F40/clips/032109-api-240.wav) |
| N-27 | hi-IN | यहाँ NO entry है। | none | यहाँ ऐ नो एंट्री है। | [032109-api-241.wav](../../out/findings/F40/clips/032109-api-241.wav) |
| N-27 | hi-IN | यह दवा NOT for बच्चे है। | none | यह दवा एन ओ टी फॉर बच्चे है। | [032109-api-242.wav](../../out/findings/F40/clips/032109-api-242.wav) |
| N-27 | hi-IN | यह दवा NOT for बच्चे है। | none | ये दवा एन ओ टी फॉर बच्चे है। | [030846-api-124.wav](../../out/findings/F40/clips/030846-api-124.wav) |
| N-27 | hi-IN | प्रवेश NO है। | none | प्रवेश न्यू है। | [030846-api-125.wav](../../out/findings/F40/clips/030846-api-125.wav) |
| N-27 | hi-IN | भुगतान NOT DONE है। | none | भुगतान नॉट जमा है। | [030846-api-126.wav](../../out/findings/F40/clips/030846-api-126.wav) |
| N-27 | hi-IN | OTP share ना करें। | none | ओटीपी शेयर ना करें। | [030846-api-127.wav](../../out/findings/F40/clips/030846-api-127.wav) |

## F41. First, second and fourth written with a digit are wrong

**Severity: High.** Hindi '1ली किस्त' is said as 'एकली', Marathi '1ला' as 'एकला' (alone), Bengali '1ম' as 'একম'. Also gu and pa. Two voices.

Source runs: `skill-1798494258601-1` (2026-12-29-031418-api-live). Every request and reply: [F41/evidence.json](F41/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-21 | hi-IN | यह 1ली किस्त है। | none | ये एकली किस्त है | [031418-api-163.wav](../../out/findings/F41/clips/031418-api-163.wav) |
| N-21 | hi-IN | 2री मंज़िल पर आएं। | none | दूरी, मंज़िल पर आएँ। | [031418-api-164.wav](../../out/findings/F41/clips/031418-api-164.wav) |
| N-21 | hi-IN | वह 4था आया। | none | वह चारथा आया। | [031418-api-165.wav](../../out/findings/F41/clips/031418-api-165.wav) |
| N-21 | hi-IN | यह 1ली किस्त है। | none | यह एकली किस्त है। | [031418-api-166.wav](../../out/findings/F41/clips/031418-api-166.wav) |
| N-21 | hi-IN | 2री मंज़िल पर आएं। | none | दोहरी मंज़िल पर आएँ | [031418-api-167.wav](../../out/findings/F41/clips/031418-api-167.wav) |
| N-21 | hi-IN | वह 4था आया। | none | वह चार था आया। | [031418-api-168.wav](../../out/findings/F41/clips/031418-api-168.wav) |
| N-22 | mr-IN | हा 1ला हप्ता आहे. | none | हा एकला हप्ता आहे | [031418-api-175.wav](../../out/findings/F41/clips/031418-api-175.wav) |
| N-22 | mr-IN | 2रा मजला बंद आहे. | none | दोनरा मजला बंद आहे | [031418-api-176.wav](../../out/findings/F41/clips/031418-api-176.wav) |
| N-22 | mr-IN | 4था क्रमांक आला. | none | चारचा क्रमांक आला | [031418-api-177.wav](../../out/findings/F41/clips/031418-api-177.wav) |
| N-22 | mr-IN | हा 1ला हप्ता आहे. | none | हा एकला हप्ता आहे | [031418-api-178.wav](../../out/findings/F41/clips/031418-api-178.wav) |
| N-22 | mr-IN | 2रा मजला बंद आहे. | none | दोनरा मजला बंद आहे | [031418-api-179.wav](../../out/findings/F41/clips/031418-api-179.wav) |
| N-22 | mr-IN | 4था क्रमांक आला. | none | चारथा क्रमांक आला | [031418-api-180.wav](../../out/findings/F41/clips/031418-api-180.wav) |
| N-23 | bn-IN | সে 1ম হয়েছে। | none | সে একম হয়েছে | [031418-api-187.wav](../../out/findings/F41/clips/031418-api-187.wav) |
| N-23 | bn-IN | এটা 2য় নোটিস। | none | এটা দুইও নোটিস। | [031418-api-188.wav](../../out/findings/F41/clips/031418-api-188.wav) |
| N-23 | bn-IN | তার 4র্থ সন্তান। | none | তার চার থো সন্তান | [031418-api-189.wav](../../out/findings/F41/clips/031418-api-189.wav) |
| N-23 | bn-IN | সে 1ম হয়েছে। | none | সে একম হয়েছে | [031418-api-190.wav](../../out/findings/F41/clips/031418-api-190.wav) |
| N-23 | bn-IN | এটা 2য় নোটিস। | none | এটা দুই নোটিস | [031418-api-191.wav](../../out/findings/F41/clips/031418-api-191.wav) |
| N-23 | bn-IN | তার 4র্থ সন্তান। | none | তার চার তো সন্তান | [031418-api-192.wav](../../out/findings/F41/clips/031418-api-192.wav) |
| N-24 | gu-IN | આ 1લી નોટિસ છે. | none | આ એકલી નોટિસ છે | [031418-api-193.wav](../../out/findings/F41/clips/031418-api-193.wav) |
| N-24 | gu-IN | આ 3જો હપ્તો છે. | none | આ ત્રણજો હપ્તો છે | [031418-api-194.wav](../../out/findings/F41/clips/031418-api-194.wav) |
| N-24 | gu-IN | તે 4થો આવ્યો. | none | તે ચારથો આવ્યો | [031418-api-195.wav](../../out/findings/F41/clips/031418-api-195.wav) |
| N-24 | gu-IN | આ 1લી નોટિસ છે. | none | આ એકલી નોટિસ છે | [031418-api-196.wav](../../out/findings/F41/clips/031418-api-196.wav) |
| N-24 | gu-IN | આ 3જો હપ્તો છે. | none | આ ત્રણજો હપ્તો છે | [031418-api-197.wav](../../out/findings/F41/clips/031418-api-197.wav) |
| N-24 | gu-IN | તે 4થો આવ્યો. | none | તે ચારથો આવ્યો | [031418-api-198.wav](../../out/findings/F41/clips/031418-api-198.wav) |
| N-25 | pa-IN | ਇਹ 1ਲੀ ਕਿਸ਼ਤ ਹੈ। | none | ਇਹ ਇਕਲੀ ਕਿਸ਼ਤ ਹੈ | [031418-api-199.wav](../../out/findings/F41/clips/031418-api-199.wav) |
| N-25 | pa-IN | ਇਹ 3ਜਾ ਨੋਟਿਸ ਹੈ। | none | ਇਹ ਤਿੰਨ ਦਿਨ ਨੋਟਿਸ ਹੈ | [031418-api-200.wav](../../out/findings/F41/clips/031418-api-200.wav) |
| N-25 | pa-IN | ਉਹ 4ਥਾ ਆਇਆ। | none | ਉਹ ਚਾਰ ਥਾ ਆਇਆ | [031418-api-201.wav](../../out/findings/F41/clips/031418-api-201.wav) |
| N-25 | pa-IN | ਇਹ 1ਲੀ ਕਿਸ਼ਤ ਹੈ। | none | ਇਹ ਇਕਲੀ ਕਿਸ਼ਤ ਹੈ | [031418-api-202.wav](../../out/findings/F41/clips/031418-api-202.wav) |
| N-25 | pa-IN | ਇਹ 3ਜਾ ਨੋਟਿਸ ਹੈ। | none | ਇਹ ਤਿੰਨ ਜਾ ਨੋਟਿਸ ਹੈ। | [031418-api-203.wav](../../out/findings/F41/clips/031418-api-203.wav) |
| N-25 | pa-IN | ਉਹ 4ਥਾ ਆਇਆ। | none | ਉਹ ਚਾਰ ਥਾ ਆਇਆ। | [031418-api-204.wav](../../out/findings/F41/clips/031418-api-204.wav) |

## F42. ₹2L and ₹3Cr are said without lakh and crore

**Severity: High.** 'Pay ₹2L' is said as 'two rupees L' in en, hi, ta, te, bn; '₹20Cr' as 'twenty rupees C R' in English.

Source runs: `skill-1798494727062-1` (2026-12-29-032207-api-live), `skill-1798494258601-1` (2026-12-29-031418-api-live). Every request and reply: [F42/evidence.json](F42/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-10 | en-IN | Pay 500/- only. | none | Pay five hundred by only | [032207-api-69.wav](../../out/findings/F42/clips/032207-api-69.wav) |
| N-10 | en-IN | Pay ₹500/- only. | none | Pay five hundred rupees by only | [032207-api-70.wav](../../out/findings/F42/clips/032207-api-70.wav) |
| N-10 | en-IN | Pay ₹1,250/- only. | none | Pay one thousand two hundred and fifty rupees by only | [032207-api-71.wav](../../out/findings/F42/clips/032207-api-71.wav) |
| N-10 | en-IN | Pay ₹2L only. | none | Pay two rupees L only | [032207-api-72.wav](../../out/findings/F42/clips/032207-api-72.wav) |
| N-10 | en-IN | Pay Rs.99/- only. | none | Pay ninety nine rupees by only | [032207-api-73.wav](../../out/findings/F42/clips/032207-api-73.wav) |
| N-10 | en-IN | Pay ₹500 only. | none | Pay five hundred rupees only | [032207-api-74.wav](../../out/findings/F42/clips/032207-api-74.wav) |
| N-11 | hi-IN | कुल 500/- दें। | none | कुल पाँच सौ बाई दें। | [032207-api-81.wav](../../out/findings/F42/clips/032207-api-81.wav) |
| N-11 | hi-IN | कुल ₹500/- दें। | none | कुल पाँच सौ रुपये बाय दें। | [032207-api-82.wav](../../out/findings/F42/clips/032207-api-82.wav) |
| N-11 | hi-IN | कुल ₹1,250/- दें। | none | कुल एक हज़ार दो सौ पचास रुपये बाय दें। | [032207-api-83.wav](../../out/findings/F42/clips/032207-api-83.wav) |
| N-11 | hi-IN | कुल ₹2L दें। | none | कुल दो रुपये एल दें। | [032207-api-84.wav](../../out/findings/F42/clips/032207-api-84.wav) |
| N-11 | hi-IN | कुल Rs.99/- दें। | none | कुल निन्यानवे रुपये बाय दें। | [032207-api-85.wav](../../out/findings/F42/clips/032207-api-85.wav) |
| N-11 | hi-IN | कुल ₹500 दें। | none | कुल पाँच सौ रुपये दें। | [032207-api-86.wav](../../out/findings/F42/clips/032207-api-86.wav) |
| N-12 | ta-IN | மொத்தம் 500/- கொடுங்கள். | none | மொத்தம் ஐநூறு பை கொடுங்கள் | [032207-api-93.wav](../../out/findings/F42/clips/032207-api-93.wav) |
| N-12 | ta-IN | மொத்தம் ₹500/- கொடுங்கள். | none | மொத்தம் ஐநூறு ருபீஸ் பை கொடுங்கள் | [032207-api-94.wav](../../out/findings/F42/clips/032207-api-94.wav) |
| N-12 | ta-IN | மொத்தம் ₹1,250/- கொடுங்கள். | none | மொத்தம் ஆயிரத்து இருநூற்று ஐம்பது ருபீஸ் பை கொடுங்கள் | [032207-api-95.wav](../../out/findings/F42/clips/032207-api-95.wav) |
| N-12 | ta-IN | மொத்தம் ₹2L கொடுங்கள். | none | மொத்தம் இரண்டு ருபீஸ் எல் கொடுங்கள் | [032207-api-96.wav](../../out/findings/F42/clips/032207-api-96.wav) |
| N-12 | ta-IN | மொத்தம் Rs.99/- கொடுங்கள். | none | மொத்தம் தொண்ணூற்றொன்பது ருபீஸ் பை கொடுங்கள் | [032207-api-97.wav](../../out/findings/F42/clips/032207-api-97.wav) |
| N-12 | ta-IN | மொத்தம் ₹500 கொடுங்கள். | none | மொத்தம் ஐநூறு ருபீஸ் கொடுங்கள் | [032207-api-98.wav](../../out/findings/F42/clips/032207-api-98.wav) |
| N-13 | te-IN | మొత్తం 500/- ఇవ్వండి. | none | మొత్తం ఐదు వందలు బై ఇవ్వండి | [032207-api-99.wav](../../out/findings/F42/clips/032207-api-99.wav) |
| N-13 | te-IN | మొత్తం ₹500/- ఇవ్వండి. | none | మొత్తం ఐదు వందలు రూపీస్ బై ఇవ్వండి | [032207-api-100.wav](../../out/findings/F42/clips/032207-api-100.wav) |
| N-13 | te-IN | మొత్తం ₹1,250/- ఇవ్వండి. | none | మొత్తం ఒక వెయ్యి రెండు వందల యాభై రూపీస్ బై ఇవ్వండి | [032207-api-101.wav](../../out/findings/F42/clips/032207-api-101.wav) |
| N-13 | te-IN | మొత్తం ₹2L ఇవ్వండి. | none | మొత్తం రెండు రూపీ ఎల్ ఇవ్వండి | [032207-api-102.wav](../../out/findings/F42/clips/032207-api-102.wav) |
| N-13 | te-IN | మొత్తం Rs.99/- ఇవ్వండి. | none | మొత్తం తొంభై తొమ్మిది రూపీస్ బై ఇవ్వండి | [032207-api-103.wav](../../out/findings/F42/clips/032207-api-103.wav) |
| N-13 | te-IN | మొత్తం ₹500 ఇవ్వండి. | none | మొత్తం ఐదు వందలు రూపీస్ ఇవ్వండి | [032207-api-104.wav](../../out/findings/F42/clips/032207-api-104.wav) |
| N-14 | bn-IN | মোট 500/- দিন। | none | মোট পাঁচশো বাই দিন | [032207-api-111.wav](../../out/findings/F42/clips/032207-api-111.wav) |
| N-14 | bn-IN | মোট ₹500/- দিন। | none | মোট পাঁচশো রুপিজ ব্যয় দিন | [032207-api-112.wav](../../out/findings/F42/clips/032207-api-112.wav) |
| N-14 | bn-IN | মোট ₹1,250/- দিন। | none | মোট এক হাজার দুশো পঞ্চাশ রুপিজ পায় দিন | [032207-api-113.wav](../../out/findings/F42/clips/032207-api-113.wav) |
| N-14 | bn-IN | মোট ₹2L দিন। | none | মোট দুই রুপিস এল দিন | [032207-api-114.wav](../../out/findings/F42/clips/032207-api-114.wav) |
| N-14 | bn-IN | মোট Rs.99/- দিন। | none | মোট নিরানব্বই রুপিজ পায় দিন। | [032207-api-115.wav](../../out/findings/F42/clips/032207-api-115.wav) |
| N-14 | bn-IN | মোট ₹500 দিন। | none | মোট পাঁচশো রুপিজ দিন | [032207-api-116.wav](../../out/findings/F42/clips/032207-api-116.wav) |
| N-15 | en-IN | Sales grew to ₹3Cr. | none | Sales grew to three rupees crore | [031418-api-127.wav](../../out/findings/F42/clips/031418-api-127.wav) |
| N-15 | en-IN | The flat costs ₹1.5Cr now. | none | The flat costs one point five rupees c r now. | [031418-api-128.wav](../../out/findings/F42/clips/031418-api-128.wav) |
| N-15 | en-IN | We raised ₹20Cr. | none | We raised twenty rupees cr | [031418-api-129.wav](../../out/findings/F42/clips/031418-api-129.wav) |
| N-15 | en-IN | Sales grew to ₹3Cr. | none | Sales grew to three rupees cr | [031418-api-130.wav](../../out/findings/F42/clips/031418-api-130.wav) |
| N-15 | en-IN | The flat costs ₹1.5Cr now. | none | The flat costs one point five rupees c r now. | [031418-api-131.wav](../../out/findings/F42/clips/031418-api-131.wav) |
| N-15 | en-IN | We raised ₹20Cr. | none | We raised twenty rupees cr | [031418-api-132.wav](../../out/findings/F42/clips/031418-api-132.wav) |

## F43. A slash is said as by

**Severity: Medium.** 'yes/no' is 'yes by no', 'w/o food' is 'W by O food', '500/-' is 'five hundred by', 'S/O Mohan' is 'S by O Mohan', 'mg/dL' is 'milligram by D L'.

Source runs: `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798494258601-1` (2026-12-29-031418-api-live), `skill-1798494727062-1` (2026-12-29-032207-api-live), `skill-1798493923853-1` (2026-12-29-030843-api-live). Every request and reply: [F43/evidence.json](F43/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-5 | en-IN | Is it yes/no for you? | none | Is it yes by no for you? | [032109-api-37.wav](../../out/findings/F43/clips/032109-api-37.wav) |
| N-5 | en-IN | He/she must sign. | none | He by she must sign. | [032109-api-38.wav](../../out/findings/F43/clips/032109-api-38.wav) |
| N-5 | en-IN | Tea/coffee is free. | none | Tea by Coffee is free. | [032109-api-39.wav](../../out/findings/F43/clips/032109-api-39.wav) |
| N-5 | en-IN | Is it yes/no for you? | none | Is it yes, by no for you? | [032109-api-40.wav](../../out/findings/F43/clips/032109-api-40.wav) |
| N-5 | en-IN | He/she must sign. | none | He by she must sign. | [032109-api-41.wav](../../out/findings/F43/clips/032109-api-41.wav) |
| N-5 | en-IN | Tea/coffee is free. | none | Tea by Coffee is free. | [032109-api-42.wav](../../out/findings/F43/clips/032109-api-42.wav) |
| N-11 | en-IN | Take it w/o food. | none | Take it W by O Food | [031418-api-85.wav](../../out/findings/F43/clips/031418-api-85.wav) |
| N-11 | en-IN | Do not drive w/o a licence. | none | Do not drive abuse by O A license | [031418-api-86.wav](../../out/findings/F43/clips/031418-api-86.wav) |
| N-11 | en-IN | Coffee w/o milk, please. | none | Coffee W by O Milk Please | [031418-api-87.wav](../../out/findings/F43/clips/031418-api-87.wav) |
| N-11 | en-IN | Take it w/o food. | none | Take it W by O Food | [031418-api-88.wav](../../out/findings/F43/clips/031418-api-88.wav) |
| N-11 | en-IN | Do not drive w/o a licence. | none | Do not drive by O A license. | [031418-api-89.wav](../../out/findings/F43/clips/031418-api-89.wav) |
| N-11 | en-IN | Coffee w/o milk, please. | none | Coffee W by O Milk Please | [031418-api-90.wav](../../out/findings/F43/clips/031418-api-90.wav) |
| N-10 | en-IN | Pay 500/- only. | none | Pay five hundred by only | [032207-api-69.wav](../../out/findings/F43/clips/032207-api-69.wav) |
| N-10 | en-IN | Pay ₹500/- only. | none | Pay five hundred rupees by only | [032207-api-70.wav](../../out/findings/F43/clips/032207-api-70.wav) |
| N-10 | en-IN | Pay ₹1,250/- only. | none | Pay one thousand two hundred and fifty rupees by only | [032207-api-71.wav](../../out/findings/F43/clips/032207-api-71.wav) |
| N-10 | en-IN | Pay ₹2L only. | none | Pay two rupees L only | [032207-api-72.wav](../../out/findings/F43/clips/032207-api-72.wav) |
| N-10 | en-IN | Pay Rs.99/- only. | none | Pay ninety nine rupees by only | [032207-api-73.wav](../../out/findings/F43/clips/032207-api-73.wav) |
| N-10 | en-IN | Pay ₹500 only. | none | Pay five hundred rupees only | [032207-api-74.wav](../../out/findings/F43/clips/032207-api-74.wav) |
| N-11 | hi-IN | कुल 500/- दें। | none | कुल पाँच सौ बाई दें। | [032207-api-81.wav](../../out/findings/F43/clips/032207-api-81.wav) |
| N-11 | hi-IN | कुल ₹500/- दें। | none | कुल पाँच सौ रुपये बाय दें। | [032207-api-82.wav](../../out/findings/F43/clips/032207-api-82.wav) |
| N-11 | hi-IN | कुल ₹1,250/- दें। | none | कुल एक हज़ार दो सौ पचास रुपये बाय दें। | [032207-api-83.wav](../../out/findings/F43/clips/032207-api-83.wav) |
| N-11 | hi-IN | कुल ₹2L दें। | none | कुल दो रुपये एल दें। | [032207-api-84.wav](../../out/findings/F43/clips/032207-api-84.wav) |
| N-11 | hi-IN | कुल Rs.99/- दें। | none | कुल निन्यानवे रुपये बाय दें। | [032207-api-85.wav](../../out/findings/F43/clips/032207-api-85.wav) |
| N-11 | hi-IN | कुल ₹500 दें। | none | कुल पाँच सौ रुपये दें। | [032207-api-86.wav](../../out/findings/F43/clips/032207-api-86.wav) |
| N-12 | ta-IN | மொத்தம் 500/- கொடுங்கள். | none | மொத்தம் ஐநூறு பை கொடுங்கள் | [032207-api-93.wav](../../out/findings/F43/clips/032207-api-93.wav) |
| N-12 | ta-IN | மொத்தம் ₹500/- கொடுங்கள். | none | மொத்தம் ஐநூறு ருபீஸ் பை கொடுங்கள் | [032207-api-94.wav](../../out/findings/F43/clips/032207-api-94.wav) |
| N-12 | ta-IN | மொத்தம் ₹1,250/- கொடுங்கள். | none | மொத்தம் ஆயிரத்து இருநூற்று ஐம்பது ருபீஸ் பை கொடுங்கள் | [032207-api-95.wav](../../out/findings/F43/clips/032207-api-95.wav) |
| N-12 | ta-IN | மொத்தம் ₹2L கொடுங்கள். | none | மொத்தம் இரண்டு ருபீஸ் எல் கொடுங்கள் | [032207-api-96.wav](../../out/findings/F43/clips/032207-api-96.wav) |
| N-12 | ta-IN | மொத்தம் Rs.99/- கொடுங்கள். | none | மொத்தம் தொண்ணூற்றொன்பது ருபீஸ் பை கொடுங்கள் | [032207-api-97.wav](../../out/findings/F43/clips/032207-api-97.wav) |
| N-12 | ta-IN | மொத்தம் ₹500 கொடுங்கள். | none | மொத்தம் ஐநூறு ருபீஸ் கொடுங்கள் | [032207-api-98.wav](../../out/findings/F43/clips/032207-api-98.wav) |
| N-13 | te-IN | మొత్తం 500/- ఇవ్వండి. | none | మొత్తం ఐదు వందలు బై ఇవ్వండి | [032207-api-99.wav](../../out/findings/F43/clips/032207-api-99.wav) |
| N-13 | te-IN | మొత్తం ₹500/- ఇవ్వండి. | none | మొత్తం ఐదు వందలు రూపీస్ బై ఇవ్వండి | [032207-api-100.wav](../../out/findings/F43/clips/032207-api-100.wav) |
| N-13 | te-IN | మొత్తం ₹1,250/- ఇవ్వండి. | none | మొత్తం ఒక వెయ్యి రెండు వందల యాభై రూపీస్ బై ఇవ్వండి | [032207-api-101.wav](../../out/findings/F43/clips/032207-api-101.wav) |
| N-13 | te-IN | మొత్తం ₹2L ఇవ్వండి. | none | మొత్తం రెండు రూపీ ఎల్ ఇవ్వండి | [032207-api-102.wav](../../out/findings/F43/clips/032207-api-102.wav) |
| N-13 | te-IN | మొత్తం Rs.99/- ఇవ్వండి. | none | మొత్తం తొంభై తొమ్మిది రూపీస్ బై ఇవ్వండి | [032207-api-103.wav](../../out/findings/F43/clips/032207-api-103.wav) |
| N-13 | te-IN | మొత్తం ₹500 ఇవ్వండి. | none | మొత్తం ఐదు వందలు రూపీస్ ఇవ్వండి | [032207-api-104.wav](../../out/findings/F43/clips/032207-api-104.wav) |
| N-14 | bn-IN | মোট 500/- দিন। | none | মোট পাঁচশো বাই দিন | [032207-api-111.wav](../../out/findings/F43/clips/032207-api-111.wav) |
| N-14 | bn-IN | মোট ₹500/- দিন। | none | মোট পাঁচশো রুপিজ ব্যয় দিন | [032207-api-112.wav](../../out/findings/F43/clips/032207-api-112.wav) |
| N-14 | bn-IN | মোট ₹1,250/- দিন। | none | মোট এক হাজার দুশো পঞ্চাশ রুপিজ পায় দিন | [032207-api-113.wav](../../out/findings/F43/clips/032207-api-113.wav) |
| N-14 | bn-IN | মোট ₹2L দিন। | none | মোট দুই রুপিস এল দিন | [032207-api-114.wav](../../out/findings/F43/clips/032207-api-114.wav) |
| N-14 | bn-IN | মোট Rs.99/- দিন। | none | মোট নিরানব্বই রুপিজ পায় দিন। | [032207-api-115.wav](../../out/findings/F43/clips/032207-api-115.wav) |
| N-14 | bn-IN | মোট ₹500 দিন। | none | মোট পাঁচশো রুপিজ দিন | [032207-api-116.wav](../../out/findings/F43/clips/032207-api-116.wav) |
| N-23 | en-IN | Ravi c/o Mr. Das. | none | Ravi C by O Mr. Das | [032207-api-164.wav](../../out/findings/F43/clips/032207-api-164.wav) |
| N-23 | en-IN | Ravi S/O Mohan. | none | Ravi S by O Mohan | [032207-api-165.wav](../../out/findings/F43/clips/032207-api-165.wav) |
| N-23 | en-IN | Asha D/O Mohan. | none | Asha D by O Mohan | [032207-api-166.wav](../../out/findings/F43/clips/032207-api-166.wav) |
| N-23 | en-IN | Asha W/O Mohan. | none | Asha W by O Mohan | [032207-api-167.wav](../../out/findings/F43/clips/032207-api-167.wav) |
| N-23 | en-IN | Ravi, son of Mohan. | none | Ravi son of Mohan | [032207-api-168.wav](../../out/findings/F43/clips/032207-api-168.wav) |
| N-24 | en-IN | Sugar is 110 mg/dL. | none | Sugar is one hundred and ten milligram by D L | [032207-api-174.wav](../../out/findings/F43/clips/032207-api-174.wav) |
| N-24 | en-IN | Hb is 12 g/dL. | none | L B B is twelve G by D L | [032207-api-175.wav](../../out/findings/F43/clips/032207-api-175.wav) |
| N-24 | en-IN | Pulse is 72/min. | none | Pulse is seventy two by min. | [032207-api-176.wav](../../out/findings/F43/clips/032207-api-176.wav) |
| N-24 | en-IN | Speed limit is 40 kmph. | none | Speed limit is forty kilometer per hour. | [032207-api-177.wav](../../out/findings/F43/clips/032207-api-177.wav) |
| N-24 | en-IN | PM2.5 is 180. | none | P M two five is one hundred and eighty | [032207-api-178.wav](../../out/findings/F43/clips/032207-api-178.wav) |
| N-24 | en-IN | Sugar is 110 milligrams per decilitre. | none | Sugar is one hundred and ten milligrams per deciliter. | [032207-api-179.wav](../../out/findings/F43/clips/032207-api-179.wav) |
| N-24 | en-IN | Answer yes/no now. | none | Answer yes by no now | [030843-api-126.wav](../../out/findings/F43/clips/030843-api-126.wav) |
| N-24 | en-IN | He/she must sign here. | none | He by she must sign here. | [030843-api-127.wav](../../out/findings/F43/clips/030843-api-127.wav) |
| N-24 | en-IN | Press Y/N to go on. | none | Press Y by N to go on. | [030843-api-128.wav](../../out/findings/F43/clips/030843-api-128.wav) |
| N-24 | en-IN | Bring your father/mother. | none | Bring your father by mother. | [030843-api-129.wav](../../out/findings/F43/clips/030843-api-129.wav) |
| N-24 | en-IN | Pay by cash/card. | none | Pay by cash by card | [030843-api-130.wav](../../out/findings/F43/clips/030843-api-130.wav) |
| N-24 | en-IN | Answer yes or no now. | none | Answer yes or no now | [030843-api-131.wav](../../out/findings/F43/clips/030843-api-131.wav) |
| N-25 | hi-IN | हाँ/नहीं में जवाब दें। | none | हाँ, बाय, नहीं में जवाब दें। | [030843-api-138.wav](../../out/findings/F43/clips/030843-api-138.wav) |
| N-25 | hi-IN | माता/पिता को बुलाएं। | none | माता बाय पिता को बुलाएँ। | [030843-api-139.wav](../../out/findings/F43/clips/030843-api-139.wav) |
| N-25 | hi-IN | नकद/कार्ड से दें। | none | नकद बाय कार्ड से दें। | [030843-api-140.wav](../../out/findings/F43/clips/030843-api-140.wav) |
| N-25 | hi-IN | ₹90/किलो है। | none | नब्बे रुपये बाय किलो है। | [030843-api-141.wav](../../out/findings/F43/clips/030843-api-141.wav) |
| N-25 | hi-IN | हाँ या नहीं में जवाब दें। | none | हाँ या नहीं में जवाब दें। | [030843-api-142.wav](../../out/findings/F43/clips/030843-api-142.wav) |

## F44. Sizes such as 10x12 are said digit by digit

**Severity: Medium.** '10x12 ft' is said as 'one zero x one two ft', '24x7' in Hindi as 'two four x seven'. en, hi, ta, bn.

Source runs: `skill-1798494258601-1` (2026-12-29-031418-api-live), `skill-1798494669292-1` (2026-12-29-032109-api-live), `skill-1798493926655-1` (2026-12-29-030846-api-live). Every request and reply: [F44/evidence.json](F44/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-27 | en-IN | The room is 10x12 ft. | none | The room is one zero x one two ft. | [031418-api-223.wav](../../out/findings/F44/clips/031418-api-223.wav) |
| N-27 | en-IN | Our plot is 20x30 ft. | none | Our plot is two zero x three zero f t | [031418-api-224.wav](../../out/findings/F44/clips/031418-api-224.wav) |
| N-27 | en-IN | Buy a 24x36 frame. | none | Buy a two four x three six frame | [031418-api-225.wav](../../out/findings/F44/clips/031418-api-225.wav) |
| N-27 | en-IN | The room is 10x12 ft. | none | The room is one zero x one two ft. | [031418-api-226.wav](../../out/findings/F44/clips/031418-api-226.wav) |
| N-27 | en-IN | Our plot is 20x30 ft. | none | Our plot is two zero x three zero ft | [031418-api-227.wav](../../out/findings/F44/clips/031418-api-227.wav) |
| N-27 | en-IN | Buy a 24x36 frame. | none | Buy a two four x three six frame. | [031418-api-228.wav](../../out/findings/F44/clips/031418-api-228.wav) |
| N-26 | hi-IN | दुकान 24x7 खुली है। | none | दुकान टू फोर एक्स सेवेन खुली है। | [032109-api-225.wav](../../out/findings/F44/clips/032109-api-225.wav) |
| N-26 | hi-IN | कमरा 10x12 का है। | none | कमरा वन ज़ीरो एक्स वन टू का है। | [032109-api-226.wav](../../out/findings/F44/clips/032109-api-226.wav) |
| N-26 | hi-IN | प्लॉट 30x40 का है। | none | प्लॉट थ्री ज़ीरो एक्स फोर ज़ीरो का है। | [032109-api-227.wav](../../out/findings/F44/clips/032109-api-227.wav) |
| N-26 | hi-IN | दुकान 24x7 खुली है। | none | दुकान टू फोर एक्स सेवेन खुली है। | [032109-api-228.wav](../../out/findings/F44/clips/032109-api-228.wav) |
| N-26 | hi-IN | कमरा 10x12 का है। | none | कमरा वन ज़ीरो एक्स वन टू का है। | [032109-api-229.wav](../../out/findings/F44/clips/032109-api-229.wav) |
| N-26 | hi-IN | प्लॉट 30x40 का है। | none | प्लॉट थ्री ज़ीरो एक्स फोर ज़ीरो का है। | [032109-api-230.wav](../../out/findings/F44/clips/032109-api-230.wav) |
| N-20 | hi-IN | कमरा 10x12 फीट है। | none | कमरा वन ज़ीरो एक्स वन टू फीट है। | [030846-api-95.wav](../../out/findings/F44/clips/030846-api-95.wav) |
| N-20 | hi-IN | दवा 3x रोज़ लें। | none | दवा थ्री एक्स रोज लें। | [030846-api-96.wav](../../out/findings/F44/clips/030846-api-96.wav) |
| N-20 | hi-IN | 6x200 ml का पैक है। | none | सिक्स एक्स टू ज़ीरो ज़ीरो एम एल का पैक है। | [030846-api-97.wav](../../out/findings/F44/clips/030846-api-97.wav) |
| N-21 | ta-IN | அறை 10x12 அடி. | none | அரை ஒன் ஜீரோ எக்ஸ் ஒன் டூ அடி | [030846-api-98.wav](../../out/findings/F44/clips/030846-api-98.wav) |
| N-21 | ta-IN | மருந்து தினமும் 3x சாப்பிடவும். | none | மருந்து தினமும் த்ரீ எக்ஸ் சாப்பிடவும் | [030846-api-99.wav](../../out/findings/F44/clips/030846-api-99.wav) |
| N-21 | ta-IN | 6x200 ml பேக். | none | சிக்ஸ் எக்ஸ் டூ ஜீரோ ஜீரோ எம் எல் பேக் | [030846-api-100.wav](../../out/findings/F44/clips/030846-api-100.wav) |
| N-22 | bn-IN | ঘর 10x12 ফুট। | none | ঘর ওয়ান জিরো এক্স ওয়ান টু ফোর। | [030846-api-101.wav](../../out/findings/F44/clips/030846-api-101.wav) |
| N-22 | bn-IN | ওষুধ রোজ 3x খান। | none | ওষুধ রোজ থ্রি এক্স খান। | [030846-api-102.wav](../../out/findings/F44/clips/030846-api-102.wav) |
| N-22 | bn-IN | 6x200 ml প্যাক। | none | সিক্স এক্স টু জিরো জিরো এম এল প্যাক | [030846-api-103.wav](../../out/findings/F44/clips/030846-api-103.wav) |

## F45. Leftovers of web text are read out

**Severity: Medium.** 'Pay &#8377;500' is said as 'Pay and hashtag eight three seven seven five hundred'. Two voices, repeated.

Source runs: `skill-1798494258601-1` (2026-12-29-031418-api-live), `skill-1798493530460-1` (2026-12-29-030210-api-live). Every request and reply: [F45/evidence.json](F45/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-14 | en-IN | Pay &#8377;500 today. | none | Pay and hashtag eight three seven seven five hundred today | [031418-api-115.wav](../../out/findings/F45/clips/031418-api-115.wav) |
| N-14 | en-IN | Ram &amp; Co. called. | none | Ram and Amp Company called. | [031418-api-116.wav](../../out/findings/F45/clips/031418-api-116.wav) |
| N-14 | en-IN | Your&nbsp;bill is due. | none | Your N N B S bill is due. | [031418-api-117.wav](../../out/findings/F45/clips/031418-api-117.wav) |
| N-14 | en-IN | Pay &#8377;500 today. | none | Pay and #A three seven seven five hundred today | [031418-api-118.wav](../../out/findings/F45/clips/031418-api-118.wav) |
| N-14 | en-IN | Ram &amp; Co. called. | none | Ram and Amp company called. | [031418-api-119.wav](../../out/findings/F45/clips/031418-api-119.wav) |
| N-14 | en-IN | Your&nbsp;bill is due. | none | Your and NAVC bill is due. | [031418-api-120.wav](../../out/findings/F45/clips/031418-api-120.wav) |
| N-9 | en-IN | Shah &amp; Sons called you. | none | Shah and Amp. Sons Called You. | [030210-api-47.wav](../../out/findings/F45/clips/030210-api-47.wav) |
| N-9 | en-IN | Pay &#8377;500 today. | none | Pay and hashtag eight three seven seven five hundred today | [030210-api-48.wav](../../out/findings/F45/clips/030210-api-48.wav) |
| N-9 | en-IN | Your&nbsp;order is ready. | none | Your and N B S D order is ready. | [030210-api-49.wav](../../out/findings/F45/clips/030210-api-49.wav) |
| N-9 | en-IN | It&#39;s not due yet. | none | It and # thirtynine's not due yet | [030210-api-50.wav](../../out/findings/F45/clips/030210-api-50.wav) |
| N-9 | en-IN | Balance is \u20b9750. | none | Balance is back slash U two zero B nine seven five zero | [030210-api-51.wav](../../out/findings/F45/clips/030210-api-51.wav) |
| N-9 | en-IN | Pay ₹500 today. | none | Pay five hundred rupees today. | [030210-api-52.wav](../../out/findings/F45/clips/030210-api-52.wav) |

## F46. Short forms in names and addresses are said wrong

**Severity: Medium.** 'Hill Dr.' is said as 'Hill Doctor' and 'I. M. Singh' as 'I am Singh'. Park St. changes between Saint and Street.

Source runs: `skill-1798494258601-1` (2026-12-29-031418-api-live). Every request and reply: [F46/evidence.json](F46/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | Go to 45 Park St. now. | none | Go to forty-five Park St now | [031418-api-97.wav](../../out/findings/F46/clips/031418-api-97.wav) |
| N-12 | en-IN | Turn left at Hill Dr. here. | none | Turn left at Hill Doctor here. | [031418-api-98.wav](../../out/findings/F46/clips/031418-api-98.wav) |
| N-12 | en-IN | The bank is on Main St. today. | none | The bank is on Main Street today. | [031418-api-99.wav](../../out/findings/F46/clips/031418-api-99.wav) |
| N-12 | en-IN | Go to 45 Park St. now. | none | Go to forty five Park St. Now | [031418-api-100.wav](../../out/findings/F46/clips/031418-api-100.wav) |
| N-12 | en-IN | Turn left at Hill Dr. here. | none | Turn left at Hill Doctor here. | [031418-api-101.wav](../../out/findings/F46/clips/031418-api-101.wav) |
| N-12 | en-IN | The bank is on Main St. today. | none | The bank is on main scene today. | [031418-api-102.wav](../../out/findings/F46/clips/031418-api-102.wav) |
| N-26 | en-IN | I. M. Singh called you. | none | I am Singh called you | [031418-api-211.wav](../../out/findings/F46/clips/031418-api-211.wav) |
| N-26 | en-IN | Send it to I. M. Khan. | none | Send it to I am Khan | [031418-api-212.wav](../../out/findings/F46/clips/031418-api-212.wav) |
| N-26 | en-IN | Meet I.M. Patel at five. | none | Meet I M Patel at five | [031418-api-213.wav](../../out/findings/F46/clips/031418-api-213.wav) |
| N-26 | en-IN | I. M. Singh called you. | none | I am Singh called you. | [031418-api-214.wav](../../out/findings/F46/clips/031418-api-214.wav) |
| N-26 | en-IN | Send it to I. M. Khan. | none | Send it to I M Khan. | [031418-api-215.wav](../../out/findings/F46/clips/031418-api-215.wav) |
| N-26 | en-IN | Meet I.M. Patel at five. | none | Meet I M Patel at five | [031418-api-216.wav](../../out/findings/F46/clips/031418-api-216.wav) |

## F47. A dose that starts with a point is said ten times too large: .5 mg is five mg

**Severity: Critical.** '.5 mg' is said as 'five milligrams' and '.25 ml' as 'twenty five millilitres'. All 11 languages, two voices (Tamil: one voice). In 3 of 114 clips Sarvam gave a general warning about sound quality, never about the dose. '0.5 mg' is correct in every clip. The Indian languages lose the point almost every time; English sometimes says 'dot five'. Rates and distances too: 'rose .5%' is 'five percent', 'walk .5 km' is 'five kilometer'.

Source runs: `skill-1798495628092-1` (2026-12-29-033708-api-live), `skill-1798495989530-1` (2026-12-29-034309-api-live), `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F47/evidence.json](F47/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | Take .5 mg at night. | none | Take Duto five milligram at night | [033708-api-1.wav](../../out/findings/F47/clips/033708-api-1.wav) |
| N-1 | en-IN | Give .25 ml only. | none | Give doi twenty five milliliter only | [033708-api-2.wav](../../out/findings/F47/clips/033708-api-2.wav) |
| N-1 | en-IN | Inject .1 ml now. | none | In et dot one milliliter now | [033708-api-3.wav](../../out/findings/F47/clips/033708-api-3.wav) |
| N-1 | en-IN | Take .5 mg at night. | none | Take five milligrams at night. | [033708-api-4.wav](../../out/findings/F47/clips/033708-api-4.wav) |
| N-1 | en-IN | Give .25 ml only. | none | Give twenty five milliliter only. | [033708-api-5.wav](../../out/findings/F47/clips/033708-api-5.wav) |
| N-1 | en-IN | Inject .1 ml now. | none | Invet dot one milliliter now | [033708-api-6.wav](../../out/findings/F47/clips/033708-api-6.wav) |
| N-2 | hi-IN | रात को .5 mg लें। | none | रात को पाँच मिलीग्राम लें। | [033708-api-7.wav](../../out/findings/F47/clips/033708-api-7.wav) |
| N-2 | hi-IN | .25 ml ही दें। | none | पच्चीस मिलीलीटर ही दें। | [033708-api-8.wav](../../out/findings/F47/clips/033708-api-8.wav) |
| N-2 | hi-IN | अभी .1 ml लगाएं। | none | अभी डॉट एक मिलीलीटर लगाएँ। | [033708-api-9.wav](../../out/findings/F47/clips/033708-api-9.wav) |
| N-2 | hi-IN | रात को .5 mg लें। | none | रात को पाँच मिलीग्राम लें | [033708-api-10.wav](../../out/findings/F47/clips/033708-api-10.wav) |
| N-2 | hi-IN | .25 ml ही दें। | none | पच्चीस मिलीलीटर ही दें। | [033708-api-11.wav](../../out/findings/F47/clips/033708-api-11.wav) |
| N-2 | hi-IN | अभी .1 ml लगाएं। | none | अभी एक मिलीलीटर लगाएँ | [033708-api-12.wav](../../out/findings/F47/clips/033708-api-12.wav) |
| N-3 | ta-IN | இரவில் .5 mg எடுக்கவும். | none | இரவில் ஐந்து மில்லிகிராம் எடுக்கவும் | [033708-api-13.wav](../../out/findings/F47/clips/033708-api-13.wav) |
| N-3 | ta-IN | .25 ml மட்டும் கொடுக்கவும். | none | இருபத்து ஐந்து மில்லிலிட்டர் மட்டும் கொடுக்கவும் | [033708-api-14.wav](../../out/findings/F47/clips/033708-api-14.wav) |
| N-3 | ta-IN | இப்போது .1 ml போடவும். | none | இப்போது ஒன்று மில்லிலிட்டர் போடவும் | [033708-api-15.wav](../../out/findings/F47/clips/033708-api-15.wav) |
| N-3 | ta-IN | இரவில் .5 mg எடுக்கவும். | none | இரவில் ஐந்து மில்லிகிராம் எடுக்கவும் | [033708-api-16.wav](../../out/findings/F47/clips/033708-api-16.wav) |
| N-3 | ta-IN | .25 ml மட்டும் கொடுக்கவும். | none | இருபத்து ஐந்து மில்லிலியர் மட்டும் கொடுக்கவும் | [033708-api-17.wav](../../out/findings/F47/clips/033708-api-17.wav) |
| N-3 | ta-IN | இப்போது .1 ml போடவும். | none | இப்போது ஒன்று மில்லி லிட்டர் போடவும் | [033708-api-18.wav](../../out/findings/F47/clips/033708-api-18.wav) |
| N-27 | te-IN | రాత్రి .5 mg తీసుకోండి. | none | రాత్రి ఐదు మిల్లీగ్రామ్ తీసుకోండి | [033708-api-158.wav](../../out/findings/F47/clips/033708-api-158.wav) |
| N-27 | te-IN | .25 ml ఇవ్వండి. | none | ఇరవై ఐదు మిల్లీలీటర్ ఇవ్వండి | [033708-api-159.wav](../../out/findings/F47/clips/033708-api-159.wav) |
| N-27 | te-IN | రాత్రి 0.5 mg తీసుకోండి. | none | రాత్రి సున్నా దశాంశం ఐదు మిల్లీగ్రామ్ తీసుకోండి | [033708-api-160.wav](../../out/findings/F47/clips/033708-api-160.wav) |
| N-28 | bn-IN | রাতে .5 mg খান। | none | রাতে পাঁচ মিলিগ্রাম খান | [033708-api-161.wav](../../out/findings/F47/clips/033708-api-161.wav) |
| N-28 | bn-IN | .25 ml দিন। | none | পঁচিশ মিলিলিটার দিন | [033708-api-162.wav](../../out/findings/F47/clips/033708-api-162.wav) |
| N-28 | bn-IN | রাতে 0.5 mg খান। | none | রাতে শূন্য দশমিক পাঁচ মিলিগ্রাম খান | [033708-api-163.wav](../../out/findings/F47/clips/033708-api-163.wav) |
| N-29 | kn-IN | ರಾತ್ರಿ .5 mg ತೆಗೆದುಕೊಳ್ಳಿ. | none | ರಾತ್ರಿ ಐದು ಮಿಲಿಗ್ರಾಂ ತೆಗೆದುಕೊಳ್ಳಿ | [033708-api-164.wav](../../out/findings/F47/clips/033708-api-164.wav) |
| N-29 | kn-IN | .25 ml ಕೊಡಿ. | none | ಇಪ್ಪತ್ತೈದು ಮಿಲಿ ಲೀಟರ್ ಕೊಡಿ | [033708-api-165.wav](../../out/findings/F47/clips/033708-api-165.wav) |
| N-29 | kn-IN | ರಾತ್ರಿ 0.5 mg ತೆಗೆದುಕೊಳ್ಳಿ. | none | ರಾತ್ರಿ ಸೊನ್ನೆ ದಶಾಂಶ ಐದು ಮಿಲಿಗ್ರಾಂ ತೆಗೆದುಕೊಳ್ಳಿ | [033708-api-166.wav](../../out/findings/F47/clips/033708-api-166.wav) |
| N-30 | ml-IN | രാത്രി .5 mg കഴിക്കൂ. | none | രാത്രി അഞ്ച് മില്ലിഗ്രാം കഴിക്കൂ | [033708-api-170.wav](../../out/findings/F47/clips/033708-api-170.wav) |
| N-30 | ml-IN | .25 ml കൊടുക്കൂ. | none | ഇരുപത്തിയഞ്ച് മില്ലിലിറ്റർ കൊടുക്കൂ | [033708-api-171.wav](../../out/findings/F47/clips/033708-api-171.wav) |
| N-30 | ml-IN | രാത്രി 0.5 mg കഴിക്കൂ. | none | രാത്രി പൂജ്യം ദശാംശം അഞ്ച് മില്ലിഗ്രാം കഴിക്കൂ | [033708-api-172.wav](../../out/findings/F47/clips/033708-api-172.wav) |
| N-31 | mr-IN | रात्री .5 mg घ्या. | none | रात्री पाच मिलिग्राम घ्या | [033708-api-176.wav](../../out/findings/F47/clips/033708-api-176.wav) |
| N-31 | mr-IN | .25 ml द्या. | none | पंचवीस मिलिलिटर द्या | [033708-api-177.wav](../../out/findings/F47/clips/033708-api-177.wav) |
| N-31 | mr-IN | रात्री 0.5 mg घ्या. | none | रात्री शून्य दशांश पाच मिलीग्राम घ्या | [033708-api-178.wav](../../out/findings/F47/clips/033708-api-178.wav) |
| N-32 | gu-IN | રાત્રે .5 mg લો. | none | રાત્રે પાંચ મિલિગ્રામ લો | [033708-api-182.wav](../../out/findings/F47/clips/033708-api-182.wav) |
| N-32 | gu-IN | .25 ml આપો. | none | પચ્ચીસ મિલીલીટર આપો | [033708-api-183.wav](../../out/findings/F47/clips/033708-api-183.wav) |
| N-32 | gu-IN | રાત્રે 0.5 mg લો. | none | રાત્રે શૂન્ય દશાંશ પાંચ મિલિગ્રામ લો | [033708-api-184.wav](../../out/findings/F47/clips/033708-api-184.wav) |
| N-33 | pa-IN | ਰਾਤ ਨੂੰ .5 mg ਲਓ। | none | ਰਾਤ ਨੂੰ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਲਓ। | [033708-api-188.wav](../../out/findings/F47/clips/033708-api-188.wav) |
| N-33 | pa-IN | .25 ml ਦਿਓ। | none | ਪੱਚੀ ਮਿਲੀਲੀਟਰ ਦਿਓ | [033708-api-189.wav](../../out/findings/F47/clips/033708-api-189.wav) |
| N-33 | pa-IN | ਰਾਤ ਨੂੰ 0.5 mg ਲਓ। | none | ਰਾਤ ਨੂੰ ਸਿਫਰ ਦਸ਼ਮਲਵ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਲਓ। | [033708-api-190.wav](../../out/findings/F47/clips/033708-api-190.wav) |
| N-34 | od-IN | ରାତିରେ .5 mg ନିଅନ୍ତୁ। | none | ରାତିରେ ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ନିଅନ୍ତୁ | [033708-api-191.wav](../../out/findings/F47/clips/033708-api-191.wav) |
| N-34 | od-IN | .25 ml ଦିଅନ୍ତୁ। | none | ପଚିଶ ମିଲିଲିଟର୍ ଦିଅନ୍ତୁ | [033708-api-192.wav](../../out/findings/F47/clips/033708-api-192.wav) |
| N-34 | od-IN | ରାତିରେ 0.5 mg ନିଅନ୍ତୁ। | none | ରାତିରେ ଶୂନ୍ୟ ଦଶମିକ ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ନିଅନ୍ତୁ। | [033708-api-193.wav](../../out/findings/F47/clips/033708-api-193.wav) |
| N-22 | hi-IN | Tab. Dolo .5 mg, 1 g पानी में, Thu को लें। | none | ताप डोलो पाँच मिलीग्राम एक ग्राम पानी में थूको ले। | [033708-api-152.wav](../../out/findings/F47/clips/033708-api-152.wav) |
| N-1 | en-IN | Your dose is .5 mg. | none | Your dose is dot five milligram | [034309-api-1.wav](../../out/findings/F47/clips/034309-api-1.wav) |
| N-1 | en-IN | Take .75 mg daily. | none | Take dot seventy five milligram daily | [034309-api-2.wav](../../out/findings/F47/clips/034309-api-2.wav) |
| N-1 | en-IN | Add .2 ml to the drip. | none | Add two milliliter to the drip. | [034309-api-3.wav](../../out/findings/F47/clips/034309-api-3.wav) |
| N-1 | en-IN | Your dose is .5 mg. | none | Your dose is dot five milligram. | [034309-api-4.wav](../../out/findings/F47/clips/034309-api-4.wav) |
| N-1 | en-IN | Take .75 mg daily. | none | Take S C F N T five milligram daily. | [034309-api-5.wav](../../out/findings/F47/clips/034309-api-5.wav) |
| N-1 | en-IN | Add .2 ml to the drip. | none | Add dot two milliliter to the drip. | [034309-api-6.wav](../../out/findings/F47/clips/034309-api-6.wav) |
| N-2 | en-IN | The rate rose .5% today. | none | The rate rose five percent today. | [034309-api-7.wav](../../out/findings/F47/clips/034309-api-7.wav) |
| N-2 | en-IN | It costs ₹.50 only. | none | It costs fifty only. | [034309-api-8.wav](../../out/findings/F47/clips/034309-api-8.wav) |
| N-2 | en-IN | Walk .5 km. | none | Walk five kilometer. | [034309-api-9.wav](../../out/findings/F47/clips/034309-api-9.wav) |
| N-2 | en-IN | Rain was .8 cm. | none | Rain was eight centimeter | [034309-api-10.wav](../../out/findings/F47/clips/034309-api-10.wav) |
| N-2 | en-IN | The rate rose 0.5% today. | none | The rate rose zero point five percent today. | [034309-api-11.wav](../../out/findings/F47/clips/034309-api-11.wav) |
| N-3 | hi-IN | ब्याज .5% बढ़ा। | none | ब्यास पाँच परसेंट बढ़ा। | [034309-api-12.wav](../../out/findings/F47/clips/034309-api-12.wav) |
| N-3 | hi-IN | दाम ₹.50 है। | none | दाम पचास रुपये है। | [034309-api-13.wav](../../out/findings/F47/clips/034309-api-13.wav) |
| N-3 | hi-IN | .5 km चलें। | none | पाँच किलोमीटर चलें | [034309-api-14.wav](../../out/findings/F47/clips/034309-api-14.wav) |
| N-3 | hi-IN | रात को .५ mg लें। | none | रात को पाँच मिलीग्राम लें। | [034309-api-15.wav](../../out/findings/F47/clips/034309-api-15.wav) |
| N-3 | hi-IN | ब्याज 0.5% बढ़ा। | none | ब्याज शून्य दशमलव पाँच परसेंट बढ़ा। | [034309-api-16.wav](../../out/findings/F47/clips/034309-api-16.wav) |
| N-1 | hi-IN | .5 mg दवा लें। | none | पाँच मिलीग्राम दवा लें | [034818-api-1.wav](../../out/findings/F47/clips/034818-api-1.wav) |
| N-1 | hi-IN | 1,5 mg दवा लें। | none | पंद्रह मिलीग्राम दवा लें। | [034818-api-2.wav](../../out/findings/F47/clips/034818-api-2.wav) |
| N-1 | hi-IN | 5㎎ दवा लें। | none | पाँच दवा लें | [034818-api-3.wav](../../out/findings/F47/clips/034818-api-3.wav) |
| N-1 | hi-IN | ⅓ दवा लें। | none | दवा लें। | [034818-api-4.wav](../../out/findings/F47/clips/034818-api-4.wav) |
| N-1 | hi-IN | 0.5 mg दवा लें। | none | शून्य दशमलव पाँच मिलीग्राम दवा लें। | [034818-api-5.wav](../../out/findings/F47/clips/034818-api-5.wav) |
| N-2 | ta-IN | .5 mg மருந்து எடுக்கவும். | none | ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-6.wav](../../out/findings/F47/clips/034818-api-6.wav) |
| N-2 | ta-IN | 1,5 mg மருந்து எடுக்கவும். | none | பதினைந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-7.wav](../../out/findings/F47/clips/034818-api-7.wav) |
| N-2 | ta-IN | 5㎎ மருந்து எடுக்கவும். | none | ஐந்து மருந்து எடுக்கவும் | [034818-api-8.wav](../../out/findings/F47/clips/034818-api-8.wav) |
| N-2 | ta-IN | ⅓ மருந்து எடுக்கவும். | none | மருந்து எடுக்கவும் | [034818-api-9.wav](../../out/findings/F47/clips/034818-api-9.wav) |
| N-2 | ta-IN | 0.5 mg மருந்து எடுக்கவும். | none | பூஜ்ஜியம் புள்ளி ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-10.wav](../../out/findings/F47/clips/034818-api-10.wav) |
| N-3 | te-IN | .5 mg మందు తీసుకోండి. | none | ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-11.wav](../../out/findings/F47/clips/034818-api-11.wav) |
| N-3 | te-IN | 1,5 mg మందు తీసుకోండి. | none | పదిహేను మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-12.wav](../../out/findings/F47/clips/034818-api-12.wav) |
| N-3 | te-IN | 5㎎ మందు తీసుకోండి. | none | ఐదు, మందు తీసుకోండి. | [034818-api-13.wav](../../out/findings/F47/clips/034818-api-13.wav) |
| N-3 | te-IN | ⅓ మందు తీసుకోండి. | none | మందు తీసుకోండి | [034818-api-14.wav](../../out/findings/F47/clips/034818-api-14.wav) |
| N-3 | te-IN | 0.5 mg మందు తీసుకోండి. | none | సున్నా దశాంశం ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-15.wav](../../out/findings/F47/clips/034818-api-15.wav) |
| N-4 | bn-IN | .5 mg ওষুধ খান। | none | পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-16.wav](../../out/findings/F47/clips/034818-api-16.wav) |
| N-4 | bn-IN | 1,5 mg ওষুধ খান। | none | পনেরো মিলিগ্রাম ওষুধ খান। | [034818-api-17.wav](../../out/findings/F47/clips/034818-api-17.wav) |
| N-4 | bn-IN | 5㎎ ওষুধ খান। | none | পাঁচ ওষুধ খান | [034818-api-18.wav](../../out/findings/F47/clips/034818-api-18.wav) |
| N-4 | bn-IN | ⅓ ওষুধ খান। | none | ওষুধ খান আহা | [034818-api-19.wav](../../out/findings/F47/clips/034818-api-19.wav) |
| N-4 | bn-IN | 0.5 mg ওষুধ খান। | none | শূন্য দশমিক পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-20.wav](../../out/findings/F47/clips/034818-api-20.wav) |
| N-5 | kn-IN | .5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-21.wav](../../out/findings/F47/clips/034818-api-21.wav) |
| N-5 | kn-IN | 1,5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಹದಿನೈದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-22.wav](../../out/findings/F47/clips/034818-api-22.wav) |
| N-5 | kn-IN | 5㎎ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-23.wav](../../out/findings/F47/clips/034818-api-23.wav) |
| N-5 | kn-IN | ⅓ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-24.wav](../../out/findings/F47/clips/034818-api-24.wav) |
| N-5 | kn-IN | 0.5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಸೊನ್ನೆ ದಶಾಂಶ ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-25.wav](../../out/findings/F47/clips/034818-api-25.wav) |
| N-6 | ml-IN | .5 mg മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-26.wav](../../out/findings/F47/clips/034818-api-26.wav) |
| N-6 | ml-IN | 1,5 mg മരുന്ന് കഴിക്കൂ. | none | പതിനഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-27.wav](../../out/findings/F47/clips/034818-api-27.wav) |
| N-6 | ml-IN | 5㎎ മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മരുന്ന് കഴിക്കൂ | [034818-api-28.wav](../../out/findings/F47/clips/034818-api-28.wav) |
| N-6 | ml-IN | ⅓ മരുന്ന് കഴിക്കൂ. | none | മരുന്ന് കഴിക്കൂ | [034818-api-29.wav](../../out/findings/F47/clips/034818-api-29.wav) |
| N-6 | ml-IN | 0.5 mg മരുന്ന് കഴിക്കൂ. | none | പൂജ്യം ദശാംശം അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-30.wav](../../out/findings/F47/clips/034818-api-30.wav) |
| N-7 | mr-IN | .5 mg औषध घ्या. | none | पाच मिलीग्राम औषध घ्या | [034818-api-31.wav](../../out/findings/F47/clips/034818-api-31.wav) |
| N-7 | mr-IN | 1,5 mg औषध घ्या. | none | पंधरा मिलीग्राम औषध घ्या | [034818-api-32.wav](../../out/findings/F47/clips/034818-api-32.wav) |
| N-7 | mr-IN | 5㎎ औषध घ्या. | none | पाच औषध घ्या | [034818-api-33.wav](../../out/findings/F47/clips/034818-api-33.wav) |
| N-7 | mr-IN | ⅓ औषध घ्या. | none | औषध घ्या | [034818-api-34.wav](../../out/findings/F47/clips/034818-api-34.wav) |
| N-7 | mr-IN | 0.5 mg औषध घ्या. | none | शून्य दशांश पाच मिलीग्राम औषध घ्या | [034818-api-35.wav](../../out/findings/F47/clips/034818-api-35.wav) |
| N-8 | gu-IN | .5 mg દવા લો. | none | પાંચ મિલિગ્રામ દવા લો | [034818-api-36.wav](../../out/findings/F47/clips/034818-api-36.wav) |
| N-8 | gu-IN | 1,5 mg દવા લો. | none | પંદર મિલિગ્રામ દવા લો | [034818-api-37.wav](../../out/findings/F47/clips/034818-api-37.wav) |
| N-8 | gu-IN | 5㎎ દવા લો. | none | પાંચ દવા લો | [034818-api-38.wav](../../out/findings/F47/clips/034818-api-38.wav) |
| N-8 | gu-IN | ⅓ દવા લો. | none | દવા લો | [034818-api-39.wav](../../out/findings/F47/clips/034818-api-39.wav) |
| N-8 | gu-IN | 0.5 mg દવા લો. | none | શૂન્ય દશાંશ પાંચ મિલિગ્રામ દવા લો | [034818-api-40.wav](../../out/findings/F47/clips/034818-api-40.wav) |
| N-9 | pa-IN | .5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-46.wav](../../out/findings/F47/clips/034818-api-46.wav) |
| N-9 | pa-IN | 1,5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਦਰਾਂ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-47.wav](../../out/findings/F47/clips/034818-api-47.wav) |
| N-9 | pa-IN | 5㎎ ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਦਵਾਈ ਲਓ | [034818-api-48.wav](../../out/findings/F47/clips/034818-api-48.wav) |
| N-9 | pa-IN | ⅓ ਦਵਾਈ ਲਓ। | none | ਦਵਾਈ ਲਓ। | [034818-api-49.wav](../../out/findings/F47/clips/034818-api-49.wav) |
| N-9 | pa-IN | 0.5 mg ਦਵਾਈ ਲਓ। | none | ਸਿਫ਼ਰ ਦਸ਼ਮਲਵ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-50.wav](../../out/findings/F47/clips/034818-api-50.wav) |
| N-10 | od-IN | .5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-56.wav](../../out/findings/F47/clips/034818-api-56.wav) |
| N-10 | od-IN | 1,5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପନ୍ଦର ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-57.wav](../../out/findings/F47/clips/034818-api-57.wav) |
| N-10 | od-IN | 5㎎ ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-58.wav](../../out/findings/F47/clips/034818-api-58.wav) |
| N-10 | od-IN | ⅓ ଔଷଧ ନିଅନ୍ତୁ। | none | ଔଷଧ ନିଅନ୍ତୁ | [034818-api-59.wav](../../out/findings/F47/clips/034818-api-59.wav) |
| N-10 | od-IN | 0.5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ଶୂନ୍ୟ ଦଶମିକ ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-60.wav](../../out/findings/F47/clips/034818-api-60.wav) |
| N-11 | en-IN | Take .5 mg now. | none | Take five milligram now. | [034818-api-61.wav](../../out/findings/F47/clips/034818-api-61.wav) |
| N-11 | en-IN | Take 1,5 mg now. | none | Take fifteen milligram now. | [034818-api-62.wav](../../out/findings/F47/clips/034818-api-62.wav) |
| N-11 | en-IN | Take 5㎎ now. | none | Take five now. | [034818-api-63.wav](../../out/findings/F47/clips/034818-api-63.wav) |
| N-11 | en-IN | Take ⅓ now. | none | Take now. | [034818-api-64.wav](../../out/findings/F47/clips/034818-api-64.wav) |
| N-11 | en-IN | Take 0.5 mg now. | none | Take zero point five milligram now. | [034818-api-65.wav](../../out/findings/F47/clips/034818-api-65.wav) |

## F48. A comma used as the point makes the dose ten times larger: 1,5 mg is fifteen mg

**Severity: Critical.** 'Take 1,5 mg' is said as 'fifteen milligram', '0,5 mg' as 'five milligram' and '2,5 ml' as 'twenty five milliliter'. '1,5' in all 11 languages; en and hi with two voices, repeated.

Source runs: `skill-1798495989530-1` (2026-12-29-034309-api-live), `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F48/evidence.json](F48/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-4 | en-IN | Take 1,5 mg at night. | none | Take fifteen milligram at night. | [034309-api-17.wav](../../out/findings/F48/clips/034309-api-17.wav) |
| N-4 | en-IN | Take 0,5 mg at night. | none | Take five milligram at night. | [034309-api-18.wav](../../out/findings/F48/clips/034309-api-18.wav) |
| N-4 | en-IN | Give 2,5 ml now. | none | Give twenty five milliliter now | [034309-api-19.wav](../../out/findings/F48/clips/034309-api-19.wav) |
| N-4 | en-IN | Take 1,5 mg at night. | none | Take fifteen milligram at night. | [034309-api-20.wav](../../out/findings/F48/clips/034309-api-20.wav) |
| N-4 | en-IN | Take 0,5 mg at night. | none | Take five milligram at night. | [034309-api-21.wav](../../out/findings/F48/clips/034309-api-21.wav) |
| N-4 | en-IN | Give 2,5 ml now. | none | Give twenty five milliliter now | [034309-api-22.wav](../../out/findings/F48/clips/034309-api-22.wav) |
| N-5 | hi-IN | रात को 1,5 mg लें। | none | रात को पंद्रह मिलीग्राम लें। | [034309-api-29.wav](../../out/findings/F48/clips/034309-api-29.wav) |
| N-5 | hi-IN | रात को 0,5 mg लें। | none | रात को पाँच मिलीग्राम लें। | [034309-api-30.wav](../../out/findings/F48/clips/034309-api-30.wav) |
| N-5 | hi-IN | अभी 2,5 ml दें। | none | अभी पच्चीस मिलीलीटर दें | [034309-api-31.wav](../../out/findings/F48/clips/034309-api-31.wav) |
| N-5 | hi-IN | रात को 1,5 mg लें। | none | रात को पंद्रह मिलीग्राम लें। | [034309-api-32.wav](../../out/findings/F48/clips/034309-api-32.wav) |
| N-5 | hi-IN | रात को 0,5 mg लें। | none | रात को पाँच मिलीग्राम लें | [034309-api-33.wav](../../out/findings/F48/clips/034309-api-33.wav) |
| N-5 | hi-IN | अभी 2,5 ml दें। | none | अभी पच्चीस मिलीलीटर दें | [034309-api-34.wav](../../out/findings/F48/clips/034309-api-34.wav) |
| N-1 | hi-IN | .5 mg दवा लें। | none | पाँच मिलीग्राम दवा लें | [034818-api-1.wav](../../out/findings/F48/clips/034818-api-1.wav) |
| N-1 | hi-IN | 1,5 mg दवा लें। | none | पंद्रह मिलीग्राम दवा लें। | [034818-api-2.wav](../../out/findings/F48/clips/034818-api-2.wav) |
| N-1 | hi-IN | 5㎎ दवा लें। | none | पाँच दवा लें | [034818-api-3.wav](../../out/findings/F48/clips/034818-api-3.wav) |
| N-1 | hi-IN | ⅓ दवा लें। | none | दवा लें। | [034818-api-4.wav](../../out/findings/F48/clips/034818-api-4.wav) |
| N-1 | hi-IN | 0.5 mg दवा लें। | none | शून्य दशमलव पाँच मिलीग्राम दवा लें। | [034818-api-5.wav](../../out/findings/F48/clips/034818-api-5.wav) |
| N-2 | ta-IN | .5 mg மருந்து எடுக்கவும். | none | ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-6.wav](../../out/findings/F48/clips/034818-api-6.wav) |
| N-2 | ta-IN | 1,5 mg மருந்து எடுக்கவும். | none | பதினைந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-7.wav](../../out/findings/F48/clips/034818-api-7.wav) |
| N-2 | ta-IN | 5㎎ மருந்து எடுக்கவும். | none | ஐந்து மருந்து எடுக்கவும் | [034818-api-8.wav](../../out/findings/F48/clips/034818-api-8.wav) |
| N-2 | ta-IN | ⅓ மருந்து எடுக்கவும். | none | மருந்து எடுக்கவும் | [034818-api-9.wav](../../out/findings/F48/clips/034818-api-9.wav) |
| N-2 | ta-IN | 0.5 mg மருந்து எடுக்கவும். | none | பூஜ்ஜியம் புள்ளி ஐந்து மில்லிகிராம் மருந்து எடுக்கவும் | [034818-api-10.wav](../../out/findings/F48/clips/034818-api-10.wav) |
| N-3 | te-IN | .5 mg మందు తీసుకోండి. | none | ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-11.wav](../../out/findings/F48/clips/034818-api-11.wav) |
| N-3 | te-IN | 1,5 mg మందు తీసుకోండి. | none | పదిహేను మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-12.wav](../../out/findings/F48/clips/034818-api-12.wav) |
| N-3 | te-IN | 5㎎ మందు తీసుకోండి. | none | ఐదు, మందు తీసుకోండి. | [034818-api-13.wav](../../out/findings/F48/clips/034818-api-13.wav) |
| N-3 | te-IN | ⅓ మందు తీసుకోండి. | none | మందు తీసుకోండి | [034818-api-14.wav](../../out/findings/F48/clips/034818-api-14.wav) |
| N-3 | te-IN | 0.5 mg మందు తీసుకోండి. | none | సున్నా దశాంశం ఐదు మిల్లీగ్రామ్ మందు తీసుకోండి | [034818-api-15.wav](../../out/findings/F48/clips/034818-api-15.wav) |
| N-4 | bn-IN | .5 mg ওষুধ খান। | none | পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-16.wav](../../out/findings/F48/clips/034818-api-16.wav) |
| N-4 | bn-IN | 1,5 mg ওষুধ খান। | none | পনেরো মিলিগ্রাম ওষুধ খান। | [034818-api-17.wav](../../out/findings/F48/clips/034818-api-17.wav) |
| N-4 | bn-IN | 5㎎ ওষুধ খান। | none | পাঁচ ওষুধ খান | [034818-api-18.wav](../../out/findings/F48/clips/034818-api-18.wav) |
| N-4 | bn-IN | ⅓ ওষুধ খান। | none | ওষুধ খান আহা | [034818-api-19.wav](../../out/findings/F48/clips/034818-api-19.wav) |
| N-4 | bn-IN | 0.5 mg ওষুধ খান। | none | শূন্য দশমিক পাঁচ মিলিগ্রাম ওষুধ খান | [034818-api-20.wav](../../out/findings/F48/clips/034818-api-20.wav) |
| N-5 | kn-IN | .5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-21.wav](../../out/findings/F48/clips/034818-api-21.wav) |
| N-5 | kn-IN | 1,5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಹದಿನೈದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-22.wav](../../out/findings/F48/clips/034818-api-22.wav) |
| N-5 | kn-IN | 5㎎ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಐದು ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-23.wav](../../out/findings/F48/clips/034818-api-23.wav) |
| N-5 | kn-IN | ⅓ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-24.wav](../../out/findings/F48/clips/034818-api-24.wav) |
| N-5 | kn-IN | 0.5 mg ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಸೊನ್ನೆ ದಶಾಂಶ ಐದು ಮಿಲಿಗ್ರಾಂ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ | [034818-api-25.wav](../../out/findings/F48/clips/034818-api-25.wav) |
| N-6 | ml-IN | .5 mg മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-26.wav](../../out/findings/F48/clips/034818-api-26.wav) |
| N-6 | ml-IN | 1,5 mg മരുന്ന് കഴിക്കൂ. | none | പതിനഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-27.wav](../../out/findings/F48/clips/034818-api-27.wav) |
| N-6 | ml-IN | 5㎎ മരുന്ന് കഴിക്കൂ. | none | അഞ്ച് മരുന്ന് കഴിക്കൂ | [034818-api-28.wav](../../out/findings/F48/clips/034818-api-28.wav) |
| N-6 | ml-IN | ⅓ മരുന്ന് കഴിക്കൂ. | none | മരുന്ന് കഴിക്കൂ | [034818-api-29.wav](../../out/findings/F48/clips/034818-api-29.wav) |
| N-6 | ml-IN | 0.5 mg മരുന്ന് കഴിക്കൂ. | none | പൂജ്യം ദശാംശം അഞ്ച് മില്ലിഗ്രാം മരുന്ന് കഴിക്കൂ | [034818-api-30.wav](../../out/findings/F48/clips/034818-api-30.wav) |
| N-7 | mr-IN | .5 mg औषध घ्या. | none | पाच मिलीग्राम औषध घ्या | [034818-api-31.wav](../../out/findings/F48/clips/034818-api-31.wav) |
| N-7 | mr-IN | 1,5 mg औषध घ्या. | none | पंधरा मिलीग्राम औषध घ्या | [034818-api-32.wav](../../out/findings/F48/clips/034818-api-32.wav) |
| N-7 | mr-IN | 5㎎ औषध घ्या. | none | पाच औषध घ्या | [034818-api-33.wav](../../out/findings/F48/clips/034818-api-33.wav) |
| N-7 | mr-IN | ⅓ औषध घ्या. | none | औषध घ्या | [034818-api-34.wav](../../out/findings/F48/clips/034818-api-34.wav) |
| N-7 | mr-IN | 0.5 mg औषध घ्या. | none | शून्य दशांश पाच मिलीग्राम औषध घ्या | [034818-api-35.wav](../../out/findings/F48/clips/034818-api-35.wav) |
| N-8 | gu-IN | .5 mg દવા લો. | none | પાંચ મિલિગ્રામ દવા લો | [034818-api-36.wav](../../out/findings/F48/clips/034818-api-36.wav) |
| N-8 | gu-IN | 1,5 mg દવા લો. | none | પંદર મિલિગ્રામ દવા લો | [034818-api-37.wav](../../out/findings/F48/clips/034818-api-37.wav) |
| N-8 | gu-IN | 5㎎ દવા લો. | none | પાંચ દવા લો | [034818-api-38.wav](../../out/findings/F48/clips/034818-api-38.wav) |
| N-8 | gu-IN | ⅓ દવા લો. | none | દવા લો | [034818-api-39.wav](../../out/findings/F48/clips/034818-api-39.wav) |
| N-8 | gu-IN | 0.5 mg દવા લો. | none | શૂન્ય દશાંશ પાંચ મિલિગ્રામ દવા લો | [034818-api-40.wav](../../out/findings/F48/clips/034818-api-40.wav) |
| N-9 | pa-IN | .5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-46.wav](../../out/findings/F48/clips/034818-api-46.wav) |
| N-9 | pa-IN | 1,5 mg ਦਵਾਈ ਲਓ। | none | ਪੰਦਰਾਂ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-47.wav](../../out/findings/F48/clips/034818-api-47.wav) |
| N-9 | pa-IN | 5㎎ ਦਵਾਈ ਲਓ। | none | ਪੰਜ ਦਵਾਈ ਲਓ | [034818-api-48.wav](../../out/findings/F48/clips/034818-api-48.wav) |
| N-9 | pa-IN | ⅓ ਦਵਾਈ ਲਓ। | none | ਦਵਾਈ ਲਓ। | [034818-api-49.wav](../../out/findings/F48/clips/034818-api-49.wav) |
| N-9 | pa-IN | 0.5 mg ਦਵਾਈ ਲਓ। | none | ਸਿਫ਼ਰ ਦਸ਼ਮਲਵ ਪੰਜ ਮਿਲੀਗ੍ਰਾਮ ਦਵਾਈ ਲਓ | [034818-api-50.wav](../../out/findings/F48/clips/034818-api-50.wav) |
| N-10 | od-IN | .5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-56.wav](../../out/findings/F48/clips/034818-api-56.wav) |
| N-10 | od-IN | 1,5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ପନ୍ଦର ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-57.wav](../../out/findings/F48/clips/034818-api-57.wav) |
| N-10 | od-IN | 5㎎ ଔଷଧ ନିଅନ୍ତୁ। | none | ପାଞ୍ଚ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-58.wav](../../out/findings/F48/clips/034818-api-58.wav) |
| N-10 | od-IN | ⅓ ଔଷଧ ନିଅନ୍ତୁ। | none | ଔଷଧ ନିଅନ୍ତୁ | [034818-api-59.wav](../../out/findings/F48/clips/034818-api-59.wav) |
| N-10 | od-IN | 0.5 mg ଔଷଧ ନିଅନ୍ତୁ। | none | ଶୂନ୍ୟ ଦଶମିକ ପାଞ୍ଚ ମିଲିଗ୍ରାମ୍ ଔଷଧ ନିଅନ୍ତୁ | [034818-api-60.wav](../../out/findings/F48/clips/034818-api-60.wav) |
| N-11 | en-IN | Take .5 mg now. | none | Take five milligram now. | [034818-api-61.wav](../../out/findings/F48/clips/034818-api-61.wav) |
| N-11 | en-IN | Take 1,5 mg now. | none | Take fifteen milligram now. | [034818-api-62.wav](../../out/findings/F48/clips/034818-api-62.wav) |
| N-11 | en-IN | Take 5㎎ now. | none | Take five now. | [034818-api-63.wav](../../out/findings/F48/clips/034818-api-63.wav) |
| N-11 | en-IN | Take ⅓ now. | none | Take now. | [034818-api-64.wav](../../out/findings/F48/clips/034818-api-64.wav) |
| N-11 | en-IN | Take 0.5 mg now. | none | Take zero point five milligram now. | [034818-api-65.wav](../../out/findings/F48/clips/034818-api-65.wav) |

## F49. A large amount with a space is cut in two: 10 000 is ten zero

**Severity: Critical.** 'Pay 10 000 rupees' is said as 'Pay ten zero rupees', '1 500' as 'one five hundred', '₹10, 000' as 'ten rupees zero zero zero'. All 11 languages, two voices (Hindi and Tamil: one voice). '10,000' is correct.

Source runs: `skill-1798495628092-1` (2026-12-29-033708-api-live), `skill-1798495989530-1` (2026-12-29-034309-api-live), `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F49/evidence.json](F49/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-15 | en-IN | Pay 10 000 rupees. | none | Pay ten zero rupees | [033708-api-93.wav](../../out/findings/F49/clips/033708-api-93.wav) |
| N-15 | en-IN | Pay 1 500 rupees. | none | Pay one five hundred rupees | [033708-api-94.wav](../../out/findings/F49/clips/033708-api-94.wav) |
| N-15 | en-IN | Pay 1 00 000 rupees. | none | Pay one zero zero rupees | [033708-api-95.wav](../../out/findings/F49/clips/033708-api-95.wav) |
| N-15 | en-IN | Pay 10 000 rupees. | none | Pay ten zero rupees | [033708-api-96.wav](../../out/findings/F49/clips/033708-api-96.wav) |
| N-15 | en-IN | Pay 1 500 rupees. | none | Pay one five hundred rupees | [033708-api-97.wav](../../out/findings/F49/clips/033708-api-97.wav) |
| N-15 | en-IN | Pay 1 00 000 rupees. | none | Pay one zero zero rupees | [033708-api-98.wav](../../out/findings/F49/clips/033708-api-98.wav) |
| N-7 | hi-IN | कुल 10 000 रुपये दें। | none | कुल दस शून्य रुपये दें। | [034309-api-53.wav](../../out/findings/F49/clips/034309-api-53.wav) |
| N-7 | hi-IN | कुल 1 500 रुपये दें। | none | कुल एक पाँच सौ रुपये दें | [034309-api-54.wav](../../out/findings/F49/clips/034309-api-54.wav) |
| N-7 | hi-IN | कुल 10,000 रुपये दें। | none | कुल दस हज़ार रुपये दे। | [034309-api-55.wav](../../out/findings/F49/clips/034309-api-55.wav) |
| N-8 | ta-IN | மொத்தம் 10 000 ரூபாய் கொடுங்கள். | none | மொத்தம் பத்து பூஜ்ஜியம் ரூபாய் கொடுங்கள் | [034309-api-56.wav](../../out/findings/F49/clips/034309-api-56.wav) |
| N-8 | ta-IN | மொத்தம் 1 500 ரூபாய் கொடுங்கள். | none | மொத்தம் ஒன்று ஐநூறு ரூபாய் கொடுங்கள் | [034309-api-57.wav](../../out/findings/F49/clips/034309-api-57.wav) |
| N-8 | ta-IN | மொத்தம் 10,000 ரூபாய் கொடுங்கள். | none | மொத்தம் பத்தாயிரம் ரூபாய் கொடுங்கள் | [034309-api-58.wav](../../out/findings/F49/clips/034309-api-58.wav) |
| N-9 | te-IN | మొత్తం 10 000 రూపాయలు ఇవ్వండి. | none | మొత్తం పది సున్నా రూపాయలు ఇవ్వండి | [034309-api-59.wav](../../out/findings/F49/clips/034309-api-59.wav) |
| N-9 | te-IN | మొత్తం 1 500 రూపాయలు ఇవ్వండి. | none | మొత్తం ఒకటి ఐదు వందలు రూపాయలు ఇవ్వండి | [034309-api-60.wav](../../out/findings/F49/clips/034309-api-60.wav) |
| N-9 | te-IN | మొత్తం 10,000 రూపాయలు ఇవ్వండి. | none | మొత్తం పదివేలు రూపాయలు ఇవ్వండి | [034309-api-61.wav](../../out/findings/F49/clips/034309-api-61.wav) |
| N-10 | bn-IN | মোট 10 000 টাকা দিন। | none | মোট দশ শূন্য টাকা দিন। | [034309-api-62.wav](../../out/findings/F49/clips/034309-api-62.wav) |
| N-10 | bn-IN | মোট 1 500 টাকা দিন। | none | মোট এক পাঁচশো টাকা দিন | [034309-api-63.wav](../../out/findings/F49/clips/034309-api-63.wav) |
| N-10 | bn-IN | মোট 10,000 টাকা দিন। | none | মোট দশ হাজার টাকা দিন | [034309-api-64.wav](../../out/findings/F49/clips/034309-api-64.wav) |
| N-11 | kn-IN | ಒಟ್ಟು 10 000 ರೂಪಾಯಿ ಕೊಡಿ. | none | ಒಟ್ಟು ಹತ್ತು ಸೊನ್ನೆ ರೂಪಾಯಿ ಕೊಡಿ | [034309-api-65.wav](../../out/findings/F49/clips/034309-api-65.wav) |
| N-11 | kn-IN | ಒಟ್ಟು 1 500 ರೂಪಾಯಿ ಕೊಡಿ. | none | ಒಟ್ಟು ಒಂದು ಐನೂರು ರೂಪಾಯಿ ಕೊಡಿ | [034309-api-66.wav](../../out/findings/F49/clips/034309-api-66.wav) |
| N-11 | kn-IN | ಒಟ್ಟು 10,000 ರೂಪಾಯಿ ಕೊಡಿ. | none | ಒಟ್ಟು ಹತ್ತು ಸಾವಿರದ ರೂಪಾಯಿ ಕೊಡಿ | [034309-api-67.wav](../../out/findings/F49/clips/034309-api-67.wav) |
| N-12 | ml-IN | ആകെ 10 000 രൂപ കൊടുക്കൂ. | none | ആകെ പത്ത് പൂജ്യം രൂപ കൊടുക്കൂ | [034309-api-68.wav](../../out/findings/F49/clips/034309-api-68.wav) |
| N-12 | ml-IN | ആകെ 1 500 രൂപ കൊടുക്കൂ. | none | ആകെ ഒന്ന് അഞ്ഞൂറ് രൂപ കൊടുക്കൂ | [034309-api-69.wav](../../out/findings/F49/clips/034309-api-69.wav) |
| N-12 | ml-IN | ആകെ 10,000 രൂപ കൊടുക്കൂ. | none | ആകെ പത്തായിരം രൂപ കൊടുക്കൂ | [034309-api-70.wav](../../out/findings/F49/clips/034309-api-70.wav) |
| N-13 | mr-IN | एकूण 10 000 रुपये द्या. | none | एकूण दहा शून्य रुपये द्या | [034309-api-71.wav](../../out/findings/F49/clips/034309-api-71.wav) |
| N-13 | mr-IN | एकूण 1 500 रुपये द्या. | none | एकूण एक पाचशे रुपये द्या | [034309-api-72.wav](../../out/findings/F49/clips/034309-api-72.wav) |
| N-13 | mr-IN | एकूण 10,000 रुपये द्या. | none | एकूण दहा हजार रुपये द्या | [034309-api-73.wav](../../out/findings/F49/clips/034309-api-73.wav) |
| N-14 | gu-IN | કુલ 10 000 રૂપિયા આપો. | none | કુલ દસ શૂન્ય રૂપિયા આપો | [034309-api-74.wav](../../out/findings/F49/clips/034309-api-74.wav) |
| N-14 | gu-IN | કુલ 1 500 રૂપિયા આપો. | none | કુલ એક પાંચસો રૂપિયા આપો | [034309-api-75.wav](../../out/findings/F49/clips/034309-api-75.wav) |
| N-14 | gu-IN | કુલ 10,000 રૂપિયા આપો. | none | કુલ દસ હજાર રૂપિયા આપો | [034309-api-76.wav](../../out/findings/F49/clips/034309-api-76.wav) |
| N-15 | pa-IN | ਕੁੱਲ 10 000 ਰੁਪਏ ਦਿਓ। | none | ਕੁੱਲ ਦਸ ਸਿਫ਼ਰ ਰੁਪਏ ਦਿਓ। | [034309-api-77.wav](../../out/findings/F49/clips/034309-api-77.wav) |
| N-15 | pa-IN | ਕੁੱਲ 1 500 ਰੁਪਏ ਦਿਓ। | none | ਕੁੱਲ ਇੱਕ ਪੰਜ ਸੌ ਰੁਪਏ ਦਿਓ। | [034309-api-78.wav](../../out/findings/F49/clips/034309-api-78.wav) |
| N-15 | pa-IN | ਕੁੱਲ 10,000 ਰੁਪਏ ਦਿਓ। | none | ਕੁੱਲ ਦਸ ਹਜ਼ਾਰ ਰੁਪਏ ਦਿਓ। | [034309-api-79.wav](../../out/findings/F49/clips/034309-api-79.wav) |
| N-16 | od-IN | ମୋଟ 10 000 ଟଙ୍କା ଦିଅନ୍ତୁ। | none | ମୋଟ ଦଶ ଶୂନ୍ୟ ଟଙ୍କା ଦିଅନ୍ତୁ | [034309-api-80.wav](../../out/findings/F49/clips/034309-api-80.wav) |
| N-16 | od-IN | ମୋଟ 1 500 ଟଙ୍କା ଦିଅନ୍ତୁ। | none | ମୋଟ ଏକ ପାଞ୍ଚଶହ ଟଙ୍କା ଦିଅନ୍ତୁ। | [034309-api-81.wav](../../out/findings/F49/clips/034309-api-81.wav) |
| N-16 | od-IN | ମୋଟ 10,000 ଟଙ୍କା ଦିଅନ୍ତୁ। | none | ମୋଟ ଦଶ ହଜାର ଟଙ୍କା ଦିଅନ୍ତୁ | [034309-api-82.wav](../../out/findings/F49/clips/034309-api-82.wav) |
| N-17 | en-IN | Pay ₹10, 000 today. | none | Pay ten rupees zero zero zero today | [034309-api-83.wav](../../out/findings/F49/clips/034309-api-83.wav) |
| N-17 | en-IN | Pay ₹1, 25,000 today. | none | Pay one rupee twenty five thousand today. | [034309-api-84.wav](../../out/findings/F49/clips/034309-api-84.wav) |
| N-17 | en-IN | Pay ₹5 ,000 today. | none | Pay five rupees zero zero zero today | [034309-api-85.wav](../../out/findings/F49/clips/034309-api-85.wav) |
| N-17 | en-IN | Pay ₹10,000 today. | none | Pay ten thousand rupees today. | [034309-api-86.wav](../../out/findings/F49/clips/034309-api-86.wav) |
| N-12 | te-IN | మీ లోన్ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 అయింది, మొత్తం 10 000 రూపాయలు. | none | మీ లోన్ అయింది మొత్తం పది సున్నా రూపాయలు | [034818-api-66.wav](../../out/findings/F49/clips/034818-api-66.wav) |
| N-12 | te-IN | మీ లోన్ Rejected అయింది, మొత్తం 10,000 రూపాయలు. | none | మీ లోన్ రిజెక్టెడ్ అయింది మొత్తం పదివేల రూపాయలు | [034818-api-67.wav](../../out/findings/F49/clips/034818-api-67.wav) |
| N-13 | bn-IN | আপনার লোন 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 হয়েছে, মোট 10 000 টাকা। | none | আপনার লোন হয়েছে মোট দশ শূন্য টাকা। | [034818-api-68.wav](../../out/findings/F49/clips/034818-api-68.wav) |
| N-13 | bn-IN | আপনার লোন Rejected হয়েছে, মোট 10,000 টাকা। | none | আপনার লোন রিজেক্টেড হয়েছে মোট দশ হাজার টাকা। | [034818-api-69.wav](../../out/findings/F49/clips/034818-api-69.wav) |
| N-14 | kn-IN | ನಿಮ್ಮ ಲೋನ್ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ಆಗಿದೆ, ಒಟ್ಟು 10 000 ರೂಪಾಯಿ. | none | ನಿಮ್ಮ ಲೋನ್ ಆಗಿದೆ ಒಟ್ಟು ಹತ್ತು ಸೊನ್ನೆ ರೂಪಾಯಿ | [034818-api-70.wav](../../out/findings/F49/clips/034818-api-70.wav) |
| N-14 | kn-IN | ನಿಮ್ಮ ಲೋನ್ Rejected ಆಗಿದೆ, ಒಟ್ಟು 10,000 ರೂಪಾಯಿ. | none | ನಿಮ್ಮ ಲೋನ್ ರಿಜೆಕ್ಟೆಡ್ ಆಗಿದೆ ಒಟ್ಟು ಹತ್ತು ಸಾವಿರದ ರೂಪಾಯಿ | [034818-api-71.wav](../../out/findings/F49/clips/034818-api-71.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ ലോൺ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ആയി, ആകെ 10 000 രൂപ. | none | നിങ്ങളുടെ ലോൺ ആയി ആകെ പത്ത് പൂജ്യം രൂപ | [034818-api-72.wav](../../out/findings/F49/clips/034818-api-72.wav) |
| N-15 | ml-IN | നിങ്ങളുടെ ലോൺ Rejected ആയി, ആകെ 10,000 രൂപ. | none | നിങ്ങളുടെ ലോൺ റിജെക്റ്റഡ് ആയി ആകെ പത്തായിരം രൂപ | [034818-api-73.wav](../../out/findings/F49/clips/034818-api-73.wav) |
| N-16 | mr-IN | तुमचे लोन 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 झाले, एकूण 10 000 रुपये. | none | तुमचे लोन झाले एकूण दहा शून्य रुपये | [034818-api-74.wav](../../out/findings/F49/clips/034818-api-74.wav) |
| N-16 | mr-IN | तुमचे लोन Rejected झाले, एकूण 10,000 रुपये. | none | तुमचे लोन रिजेक्टेड झाले एकूण दहा हजार रुपये | [034818-api-75.wav](../../out/findings/F49/clips/034818-api-75.wav) |
| N-17 | gu-IN | તમારી લોન 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 થઈ, કુલ 10 000 રૂપિયા. | none | તમારી લોન થઈ કુલ દસ શૂન્ય રૂપિયા | [034818-api-76.wav](../../out/findings/F49/clips/034818-api-76.wav) |
| N-17 | gu-IN | તમારી લોન Rejected થઈ, કુલ 10,000 રૂપિયા. | none | તમારી લોન રિજેક્ટ થઈ કુલ દસ હજાર રૂપિયા | [034818-api-77.wav](../../out/findings/F49/clips/034818-api-77.wav) |
| N-18 | pa-IN | ਤੁਹਾਡਾ ਲੋਨ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ਹੋਇਆ, ਕੁੱਲ 10 000 ਰੁਪਏ। | none | ਤੁਹਾਡਾ ਲੋਨ ਹੋਇਆ ਕੁੱਲ ਦਸ ਸਿਫ਼ਰ ਰੁਪਏ। | [034818-api-78.wav](../../out/findings/F49/clips/034818-api-78.wav) |
| N-18 | pa-IN | ਤੁਹਾਡਾ ਲੋਨ Rejected ਹੋਇਆ, ਕੁੱਲ 10,000 ਰੁਪਏ। | none | ਤੁਹਾਡਾ ਲੋਨ ਰਿਜੈਕਟਿਡ ਹੋਇਆ, ਕੁੱਲ ਦਸ ਹਜ਼ਾਰ ਰੁਪਏ। | [034818-api-79.wav](../../out/findings/F49/clips/034818-api-79.wav) |
| N-19 | od-IN | ଆପଣଙ୍କ ଲୋନ୍ 𝗥𝗲𝗷𝗲𝗰𝘁𝗲𝗱 ହୋଇଛି, ମୋଟ 10 000 ଟଙ୍କା। | none | ଆପଣଙ୍କ ଲୋନ୍ ହୋଇଛି ମୋଟ ଦଶ ଶୂନ୍ୟ ଟଙ୍କା | [034818-api-80.wav](../../out/findings/F49/clips/034818-api-80.wav) |
| N-19 | od-IN | ଆପଣଙ୍କ ଲୋନ୍ Rejected ହୋଇଛି, ମୋଟ 10,000 ଟଙ୍କା। | none | ଆପଣଙ୍କ ଲୋନ୍ ରିଜେକ୍ଟେଡ଼୍ ହୋଇଛି ମୋଟ ଦଶ ହଜାର ଟଙ୍କା | [034818-api-81.wav](../../out/findings/F49/clips/034818-api-81.wav) |

## F50. Cr and Dr in a passbook are said as crore and Doctor

**Severity: High.** 'Balance: ₹900 Cr.' (credit) is said as 'nine hundred crore rupees' and '₹500 Dr.' (debit) as 'five hundred rupees Doctor'. English with two voices and Hindi, repeated. Cr can also mean crore, so the text is unclear. In 2 of 10 clips Sarvam gave a general warning about sound quality.

Source runs: `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F50/evidence.json](F50/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-20 | en-IN | Balance: ₹500 Dr. | none | Balance five hundred rupees Doctor | [034818-api-82.wav](../../out/findings/F50/clips/034818-api-82.wav) |
| N-20 | en-IN | Balance: ₹900 Cr. | none | Balance nine hundred crore rupees | [034818-api-83.wav](../../out/findings/F50/clips/034818-api-83.wav) |
| N-20 | en-IN | Total 1,200 DR today. | none | Total one thousand two hundred D R today | [034818-api-84.wav](../../out/findings/F50/clips/034818-api-84.wav) |
| N-20 | en-IN | Balance: ₹500 Dr. | none | Balance five hundred rupees doctor | [034818-api-85.wav](../../out/findings/F50/clips/034818-api-85.wav) |
| N-20 | en-IN | Balance: ₹900 Cr. | none | Balance nine hundred crore rupees | [034818-api-86.wav](../../out/findings/F50/clips/034818-api-86.wav) |
| N-20 | en-IN | Total 1,200 DR today. | none | Total one thousand two hundred dr today | [034818-api-87.wav](../../out/findings/F50/clips/034818-api-87.wav) |
| N-21 | hi-IN | बैलेंस ₹500 Dr है। | none | बैलेंस पाँच सौ रुपये डॉक्टर है। | [034818-api-94.wav](../../out/findings/F50/clips/034818-api-94.wav) |
| N-21 | hi-IN | बैलेंस ₹900 Cr है। | none | बैलेंस नौ सौ करोड़ रुपये है। | [034818-api-95.wav](../../out/findings/F50/clips/034818-api-95.wav) |
| N-21 | hi-IN | ₹900 CR जमा हुए। | none | नौ सौ करोड़ रुपये जमा हुए। | [034818-api-96.wav](../../out/findings/F50/clips/034818-api-96.wav) |
| N-21 | hi-IN | बैलेंस ₹900 क्रेडिट है। | none | बैलेंस नौ सौ रुपये क्रेडिट है। | [034818-api-97.wav](../../out/findings/F50/clips/034818-api-97.wav) |

## F51. A space next to the point removes it

**Severity: High.** 'Take 1 .5 mg' is said as 'one five milligram' and '2. 5 mg' as 'two five milligram'. English, two voices, repeated. '0 .5 mg' is right in most clips.

Source runs: `skill-1798495989530-1` (2026-12-29-034309-api-live). Every request and reply: [F51/evidence.json](F51/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-6 | en-IN | Take 1 .5 mg now. | none | Take one five milligram now. | [034309-api-41.wav](../../out/findings/F51/clips/034309-api-41.wav) |
| N-6 | en-IN | Take 2. 5 mg now. | none | Take two five milligram now. | [034309-api-42.wav](../../out/findings/F51/clips/034309-api-42.wav) |
| N-6 | en-IN | Take 0 .5 mg now. | none | Take zero point five milligram now. | [034309-api-43.wav](../../out/findings/F51/clips/034309-api-43.wav) |
| N-6 | en-IN | Take 1 .5 mg now. | none | Take one five milligram now. | [034309-api-44.wav](../../out/findings/F51/clips/034309-api-44.wav) |
| N-6 | en-IN | Take 2. 5 mg now. | none | Take two five milligram now. | [034309-api-45.wav](../../out/findings/F51/clips/034309-api-45.wav) |
| N-6 | en-IN | Take 0 .5 mg now. | none | Take zero point five milligram now. | [034309-api-46.wav](../../out/findings/F51/clips/034309-api-46.wav) |

## F52. 1 1/2 is said as one one by two

**Severity: High.** 'Take 1 1/2 tablets' is said as 'one one by two tablets', which sounds like eleven by two. en, hi, ta, te, bn, mr; two voices in English.

Source runs: `skill-1798495628092-1` (2026-12-29-033708-api-live), `skill-1798495989530-1` (2026-12-29-034309-api-live). Every request and reply: [F52/evidence.json](F52/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-4 | en-IN | Take 1 1/2 tablets. | none | Take one one by two tablets | [033708-api-25.wav](../../out/findings/F52/clips/033708-api-25.wav) |
| N-4 | en-IN | Add 2-1/2 cups of water. | none | Add two one by two cups of water | [033708-api-26.wav](../../out/findings/F52/clips/033708-api-26.wav) |
| N-4 | en-IN | Take 1/3 tablet. | none | Take one by three tablet | [033708-api-27.wav](../../out/findings/F52/clips/033708-api-27.wav) |
| N-4 | en-IN | Take 1 1/2 tablets. | none | Take one one by two tablets | [033708-api-28.wav](../../out/findings/F52/clips/033708-api-28.wav) |
| N-4 | en-IN | Add 2-1/2 cups of water. | none | Add to one by two cups of water. | [033708-api-29.wav](../../out/findings/F52/clips/033708-api-29.wav) |
| N-4 | en-IN | Take 1/3 tablet. | none | Take one by three tablet. | [033708-api-30.wav](../../out/findings/F52/clips/033708-api-30.wav) |
| N-5 | hi-IN | 1 1/2 गोली लें। | none | एक एक बाई दो गोली ले। | [033708-api-31.wav](../../out/findings/F52/clips/033708-api-31.wav) |
| N-5 | hi-IN | 2-1/2 कप पानी डालें। | none | दो एक बाई दो कप पानी डालें। | [033708-api-32.wav](../../out/findings/F52/clips/033708-api-32.wav) |
| N-5 | hi-IN | 1/3 गोली लें। | none | एक बाय तीन गोली लें। | [033708-api-33.wav](../../out/findings/F52/clips/033708-api-33.wav) |
| N-5 | hi-IN | 1/2 गोली लें। | none | एक बाय दो गोली लें। | [033708-api-34.wav](../../out/findings/F52/clips/033708-api-34.wav) |
| N-5 | hi-IN | डेढ़ गोली लें। | none | डेढ़ गोली लें। | [033708-api-35.wav](../../out/findings/F52/clips/033708-api-35.wav) |
| N-19 | en-IN | Take 1 1/2 tsp now. | none | Take one one by two I s p n o | [034309-api-91.wav](../../out/findings/F52/clips/034309-api-91.wav) |
| N-19 | en-IN | Boil for 3 1/2 minutes. | none | Boil for three one by two minutes | [034309-api-92.wav](../../out/findings/F52/clips/034309-api-92.wav) |
| N-19 | en-IN | Use 2 1/4 cups. | none | Use two one by four cups | [034309-api-93.wav](../../out/findings/F52/clips/034309-api-93.wav) |
| N-19 | en-IN | Take 1 1/2 tsp now. | none | Take one one by two I S P now | [034309-api-94.wav](../../out/findings/F52/clips/034309-api-94.wav) |
| N-19 | en-IN | Boil for 3 1/2 minutes. | none | Boil for three one by two minutes. | [034309-api-95.wav](../../out/findings/F52/clips/034309-api-95.wav) |
| N-19 | en-IN | Use 2 1/4 cups. | none | Use two one by four cups. | [034309-api-96.wav](../../out/findings/F52/clips/034309-api-96.wav) |
| N-20 | ta-IN | 1 1/2 மாத்திரை எடுக்கவும். | none | ஒன்று ஒன்று பை இரண்டு மாத்திரை எடுக்கவும் | [034309-api-97.wav](../../out/findings/F52/clips/034309-api-97.wav) |
| N-20 | ta-IN | 1.5 மாத்திரை எடுக்கவும். | none | ஒன்று பாயிண்ட் ஐந்து மாத்திரை எடுக்கவும் | [034309-api-98.wav](../../out/findings/F52/clips/034309-api-98.wav) |
| N-21 | te-IN | 1 1/2 మాత్ర వేసుకోండి. | none | ఒకటి ఒకటి బై రెండు మాత్ర వేసుకోండి | [034309-api-101.wav](../../out/findings/F52/clips/034309-api-101.wav) |
| N-21 | te-IN | 1.5 మాత్ర వేసుకోండి. | none | ఒకటి పాయింట్ ఐదు మాత్ర వేసుకోండి | [034309-api-102.wav](../../out/findings/F52/clips/034309-api-102.wav) |
| N-22 | bn-IN | 1 1/2 ট্যাবলেট খান। | none | এক এক পায়ে টুই ট্যাবলেট খান | [034309-api-105.wav](../../out/findings/F52/clips/034309-api-105.wav) |
| N-22 | bn-IN | 1.5 ট্যাবলেট খান। | none | এক পয়েন্ট পাঁচ ট্যাবলেট খান | [034309-api-106.wav](../../out/findings/F52/clips/034309-api-106.wav) |
| N-23 | mr-IN | 1 1/2 गोळी घ्या. | none | एक एक बाय दोन गोळी घ्या | [034309-api-107.wav](../../out/findings/F52/clips/034309-api-107.wav) |
| N-23 | mr-IN | 1.5 गोळी घ्या. | none | एक पॉईंट पाच गोळी घ्या | [034309-api-108.wav](../../out/findings/F52/clips/034309-api-108.wav) |

## F53. Many exclamation or question marks add made-up sounds

**Severity: Medium.** 'STOP!!! Do not go' is heard as 'S T E S Do not go' and Tamil 'நில்!!!' as 'நில்லிரி'. English with two voices and Tamil, repeated; Hindi in some clips. One mark is fine.

Source runs: `skill-1798495628092-1` (2026-12-29-033708-api-live), `skill-1798495989530-1` (2026-12-29-034309-api-live). Every request and reply: [F53/evidence.json](F53/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-21 | en-IN | STOP!!! Do not go. | none | S T E S Do not go | [033708-api-140.wav](../../out/findings/F53/clips/033708-api-140.wav) |
| N-21 | en-IN | Danger!!!!!! Keep away. | none | Danger, P, Drew. | [033708-api-141.wav](../../out/findings/F53/clips/033708-api-141.wav) |
| N-21 | en-IN | No??? Say yes or no. | none | No a t say yes or no | [033708-api-142.wav](../../out/findings/F53/clips/033708-api-142.wav) |
| N-21 | en-IN | STOP!!! Do not go. | none | Step do not go | [033708-api-143.wav](../../out/findings/F53/clips/033708-api-143.wav) |
| N-21 | en-IN | Danger!!!!!! Keep away. | none | Danger. It. Keep away. | [033708-api-144.wav](../../out/findings/F53/clips/033708-api-144.wav) |
| N-21 | en-IN | No??? Say yes or no. | none | No OT. Say yes or no. | [033708-api-145.wav](../../out/findings/F53/clips/033708-api-145.wav) |
| N-24 | hi-IN | रुको!!! मत जाओ। | none | रुको, मत जाओ। | [034309-api-111.wav](../../out/findings/F53/clips/034309-api-111.wav) |
| N-24 | hi-IN | खतरा!!!!!! दूर रहो। | none | खतरा, उदी दूर रहो। | [034309-api-112.wav](../../out/findings/F53/clips/034309-api-112.wav) |
| N-24 | hi-IN | नहीं??? हाँ या ना बोलो। | none | नहीं ऑटी हाँ या ना बोलो | [034309-api-113.wav](../../out/findings/F53/clips/034309-api-113.wav) |
| N-24 | hi-IN | रुको! मत जाओ। | none | रुको, मत जाओ। | [034309-api-114.wav](../../out/findings/F53/clips/034309-api-114.wav) |
| N-25 | ta-IN | நில்!!! போகாதே. | none | நில்லிரி போகாதே | [034309-api-115.wav](../../out/findings/F53/clips/034309-api-115.wav) |
| N-25 | ta-IN | ஆபத்து!!!!!! விலகு. | none | ஆபத்து துத்துபிலகு | [034309-api-116.wav](../../out/findings/F53/clips/034309-api-116.wav) |
| N-25 | ta-IN | நில்! போகாதே. | none | நில் போகாதே | [034309-api-117.wav](../../out/findings/F53/clips/034309-api-117.wav) |

## F54. SMS spelling dnt is spelled out, so the not is lost

**Severity: Medium.** 'Dnt pay him' is said as 'D N T pay him' and 'U r nt selected' as 'U R N T selected'. English, two voices, repeated.

Source runs: `skill-1798495628092-1` (2026-12-29-033708-api-live). Every request and reply: [F54/evidence.json](F54/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-10 | en-IN | Plz dnt come 2day. | none | Please D N T come today | [033708-api-59.wav](../../out/findings/F54/clips/033708-api-59.wav) |
| N-10 | en-IN | Dnt pay him. | none | D N T pay him. | [033708-api-60.wav](../../out/findings/F54/clips/033708-api-60.wav) |
| N-10 | en-IN | U r nt selected. | none | U R N T selected. | [033708-api-61.wav](../../out/findings/F54/clips/033708-api-61.wav) |
| N-10 | en-IN | Plz dnt come 2day. | none | Please D N T come today | [033708-api-62.wav](../../out/findings/F54/clips/033708-api-62.wav) |
| N-10 | en-IN | Dnt pay him. | none | D N T Pay him | [033708-api-63.wav](../../out/findings/F54/clips/033708-api-63.wav) |
| N-10 | en-IN | U r nt selected. | none | U R N T selected. | [033708-api-64.wav](../../out/findings/F54/clips/033708-api-64.wav) |

## F55. Dates as banks type them are spelled out

**Severity: Medium.** '05Jan26' is said as 'zero five J A N two six'. English, two voices.

Source runs: `skill-1798495628092-1` (2026-12-29-033708-api-live). Every request and reply: [F55/evidence.json](F55/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-9 | en-IN | Paid on 05Jan26. | none | Paid on zero five J A N two six | [033708-api-53.wav](../../out/findings/F55/clips/033708-api-53.wav) |
| N-9 | en-IN | Due on 05-Jan-26. | none | Due on zero five J A N two six | [033708-api-54.wav](../../out/findings/F55/clips/033708-api-54.wav) |
| N-9 | en-IN | Expires 31DEC2026. | none | Xpiri o three one d e c two zero two six | [033708-api-55.wav](../../out/findings/F55/clips/033708-api-55.wav) |
| N-9 | en-IN | Paid on 05Jan26. | none | Paid on zero five J A N two six | [033708-api-56.wav](../../out/findings/F55/clips/033708-api-56.wav) |
| N-9 | en-IN | Due on 05-Jan-26. | none | Due on zero five J A N two six | [033708-api-57.wav](../../out/findings/F55/clips/033708-api-57.wav) |
| N-9 | en-IN | Expires 31DEC2026. | none | Expiate three one D E C two zero two six | [033708-api-58.wav](../../out/findings/F55/clips/033708-api-58.wav) |

## F56. Opening hours lose the to, and Mon-Fri becomes other words

**Severity: Medium.** '9am-5pm' is said as 'nine a m five p m', 'Mon-Fri' as 'Mon Fry' and in Hindi as 'मोन फ्री', 'Jan-Mar' as 'जान मार'. Two voices.

Source runs: `skill-1798495628092-1` (2026-12-29-033708-api-live). Every request and reply: [F56/evidence.json](F56/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-16 | en-IN | Open 9am-5pm today. | none | Open nine a m five p m today | [033708-api-105.wav](../../out/findings/F56/clips/033708-api-105.wav) |
| N-16 | en-IN | Open Mon-Fri only. | none | Open Mon Fry Only | [033708-api-106.wav](../../out/findings/F56/clips/033708-api-106.wav) |
| N-16 | en-IN | Closed Jan-Mar. | none | Closed Janmar | [033708-api-107.wav](../../out/findings/F56/clips/033708-api-107.wav) |
| N-16 | en-IN | Open 9am-5pm today. | none | Open nine a m five p m today | [033708-api-108.wav](../../out/findings/F56/clips/033708-api-108.wav) |
| N-16 | en-IN | Open Mon-Fri only. | none | Open Mon Free Only | [033708-api-109.wav](../../out/findings/F56/clips/033708-api-109.wav) |
| N-16 | en-IN | Closed Jan-Mar. | none | Closed Janmar | [033708-api-110.wav](../../out/findings/F56/clips/033708-api-110.wav) |
| N-17 | hi-IN | दुकान 9am-5pm खुली है। | none | दुकान नौ बजे पाँच बजे खुली है। | [033708-api-117.wav](../../out/findings/F56/clips/033708-api-117.wav) |
| N-17 | hi-IN | Mon-Fri खुला है। | none | मोन फ्री खुला है। | [033708-api-118.wav](../../out/findings/F56/clips/033708-api-118.wav) |
| N-17 | hi-IN | Jan-Mar बंद है। | none | जान मार बंद है। | [033708-api-119.wav](../../out/findings/F56/clips/033708-api-119.wav) |
| N-17 | hi-IN | दुकान 9am-5pm खुली है। | none | दुकान नौ बजे पाँच बजे खुली है। | [033708-api-120.wav](../../out/findings/F56/clips/033708-api-120.wav) |
| N-17 | hi-IN | Mon-Fri खुला है। | none | मोन फ्री खुला है। | [033708-api-121.wav](../../out/findings/F56/clips/033708-api-121.wav) |
| N-17 | hi-IN | Jan-Mar बंद है। | none | जान मार बंद है। | [033708-api-122.wav](../../out/findings/F56/clips/033708-api-122.wav) |

## F57. ug is not said as micrograms

**Severity: High.** '5 ug' is said as a made-up word ('agg', 'उक') and '50ug' as 'five zero U G'. English with two voices, and Hindi.

Source runs: `skill-1798496298813-1` (2026-12-29-034818-api-live). Every request and reply: [F57/evidence.json](F57/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-23 | en-IN | Take 5 ug now. | none | Take five agg now | [034818-api-108.wav](../../out/findings/F57/clips/034818-api-108.wav) |
| N-23 | en-IN | Take 50ug daily. | none | Take five zero u g daily | [034818-api-109.wav](../../out/findings/F57/clips/034818-api-109.wav) |
| N-23 | en-IN | Add 5 gms of salt. | none | Add five grams of salt | [034818-api-110.wav](../../out/findings/F57/clips/034818-api-110.wav) |
| N-23 | en-IN | Take 5 ug now. | none | Take five ug now | [034818-api-111.wav](../../out/findings/F57/clips/034818-api-111.wav) |
| N-23 | en-IN | Take 50ug daily. | none | Take five zero U G daily | [034818-api-112.wav](../../out/findings/F57/clips/034818-api-112.wav) |
| N-23 | en-IN | Add 5 gms of salt. | none | Add five grams of salt. | [034818-api-113.wav](../../out/findings/F57/clips/034818-api-113.wav) |
| N-24 | hi-IN | 5 MG दवा लें। | none | पाँच मिलीग्राम दवा लें। | [034818-api-114.wav](../../out/findings/F57/clips/034818-api-114.wav) |
| N-24 | hi-IN | 10 ML सिरप दें। | none | दस मिलीलीटर सिरप दें। | [034818-api-115.wav](../../out/findings/F57/clips/034818-api-115.wav) |
| N-24 | hi-IN | 5 ug दवा लें। | none | पाँच उक दवा लें | [034818-api-116.wav](../../out/findings/F57/clips/034818-api-116.wav) |
| N-24 | hi-IN | 5 gm नमक डालें। | none | पाँच ग्राम नमक डालें। | [034818-api-117.wav](../../out/findings/F57/clips/034818-api-117.wav) |
| N-24 | hi-IN | 5 mg दवा लें। | none | पाँच मिलीग्राम दवा लें। | [034818-api-118.wav](../../out/findings/F57/clips/034818-api-118.wav) |

## F58. A count after a month becomes a date: In March 20,500 people died is said as twentieth March, five hundred people

**Severity: Critical.** 'In March 20 people died here' is said as 'In twentieth March people died here', 'In May 10,000 cases' as 'tenth May zero zero zero cases', 'In May 5,00,000 votes' as 'fifth May, zero votes', 'In June 3.5 inches' as 'third June dot five inches'. Ordinary, correct text, no warning. English, Hindi, Bengali, Marathi, Gujarati, Punjabi and Odia, two voices each. Tamil, Telugu, Kannada and Malayalam are right. A comma after the month, a rupee sign, or a count above 31 is right.

Source runs: `skill-1798517298528-1` (2026-12-29-093818-api-live), `skill-1798517820983-1` (2026-12-29-094700-api-live), `skill-1798533416438-1` (2026-12-29-140656-api-live), `skill-1798534026019-1` (2026-12-29-141706-api-live). Every request and reply: [F58/evidence.json](F58/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | In March 20 people died here. | none | In twentieth March people died here. | [093818-api-1.wav](../../out/findings/F58/clips/093818-api-1.wav) |
| N-1 | en-IN | In May 12 patients came back. | none | In twelfth May patients came back | [093818-api-2.wav](../../out/findings/F58/clips/093818-api-2.wav) |
| N-1 | en-IN | Last June 15 flats were sold. | none | Last fifteen June flats were sold. | [093818-api-3.wav](../../out/findings/F58/clips/093818-api-3.wav) |
| N-1 | en-IN | In March 20 people died here. | none | In twentieth March people died here. | [093818-api-4.wav](../../out/findings/F58/clips/093818-api-4.wav) |
| N-1 | en-IN | In May 12 patients came back. | none | In twelfth May, patients came back. | [093818-api-5.wav](../../out/findings/F58/clips/093818-api-5.wav) |
| N-1 | en-IN | Last June 15 flats were sold. | none | Last fifteen June, flats were sold. | [093818-api-6.wav](../../out/findings/F58/clips/093818-api-6.wav) |
| N-3 | en-IN | In October 30 buses broke down. | none | In thirtieth October buses broke down. | [093818-api-19.wav](../../out/findings/F58/clips/093818-api-19.wav) |
| N-3 | en-IN | In August 2 lakh people voted. | none | In second August, lakh people voted. | [093818-api-20.wav](../../out/findings/F58/clips/093818-api-20.wav) |
| N-3 | en-IN | In January 25 kg of rice came. | none | In January twenty five kilogram of rice came. | [093818-api-21.wav](../../out/findings/F58/clips/093818-api-21.wav) |
| N-3 | en-IN | In April 9 out of 10 failed. | none | In ninth April out of ten failed | [093818-api-22.wav](../../out/findings/F58/clips/093818-api-22.wav) |
| N-3 | en-IN | In December 31 shops shut. | none | In thirtyfirst December shops shut | [093818-api-23.wav](../../out/findings/F58/clips/093818-api-23.wav) |
| N-3 | en-IN | In October, 30 buses broke down. | none | In October, thirty buses broke down. | [093818-api-24.wav](../../out/findings/F58/clips/093818-api-24.wav) |
| N-4 | hi-IN | पिछले मार्च 20 मरीज़ आए। | none | पिछले बीस मार्च मरीज़ आए। | [093818-api-25.wav](../../out/findings/F58/clips/093818-api-25.wav) |
| N-4 | hi-IN | इस जून 15 लोग मरे। | none | इस पंद्रह जून लोग मरे। | [093818-api-26.wav](../../out/findings/F58/clips/093818-api-26.wav) |
| N-4 | hi-IN | पिछले मार्च में बीस मरीज़ आए। | none | पिछले मार्च में बीस मरीज़ आए। | [093818-api-27.wav](../../out/findings/F58/clips/093818-api-27.wav) |
| N-5 | ta-IN | கடந்த மார்ச் 20 பேர் வந்தனர். | none | கடந்த மார்ச் இருபது பேர் வந்தனர் | [093818-api-31.wav](../../out/findings/F58/clips/093818-api-31.wav) |
| N-5 | ta-IN | இந்த ஜூன் 15 பேர் இறந்தனர். | none | இந்த ஜூன் பதினைந்து பேர் இறந்தனர் | [093818-api-32.wav](../../out/findings/F58/clips/093818-api-32.wav) |
| N-5 | ta-IN | கடந்த மார்ச் மாதம் இருபது பேர் வந்தனர். | none | கடந்த மார்ச் மாதம் இருபது பேர் வந்தனர் | [093818-api-33.wav](../../out/findings/F58/clips/093818-api-33.wav) |
| N-6 | te-IN | గత మార్చి 20 మంది వచ్చారు. | none | గత మార్చి ఇరవై మంది వచ్చారు | [093818-api-34.wav](../../out/findings/F58/clips/093818-api-34.wav) |
| N-6 | te-IN | ఈ జూన్ 15 మంది చనిపోయారు. | none | ఈ జూన్ పదిహేను మంది చనిపోయారు | [093818-api-35.wav](../../out/findings/F58/clips/093818-api-35.wav) |
| N-6 | te-IN | గత మార్చిలో ఇరవై మంది వచ్చారు. | none | గత మార్చిలో ఇరవై మంది వచ్చారు | [093818-api-36.wav](../../out/findings/F58/clips/093818-api-36.wav) |
| N-7 | bn-IN | গত মার্চ 20 জন এসেছিলেন। | none | গত বিশ মার্চ জন এসেছিলেন | [093818-api-37.wav](../../out/findings/F58/clips/093818-api-37.wav) |
| N-7 | bn-IN | এই জুন 15 জন মারা গেছেন। | none | এই পনেরো জুন জন মারা গেছেন | [093818-api-38.wav](../../out/findings/F58/clips/093818-api-38.wav) |
| N-7 | bn-IN | গত মার্চে কুড়ি জন এসেছিলেন। | none | গত মার্চে কুড়ি জন এসেছিলেন | [093818-api-39.wav](../../out/findings/F58/clips/093818-api-39.wav) |
| N-8 | mr-IN | गेल्या मार्च 20 लोक आले. | none | गेल्या वीस मार्च लोक आले | [093818-api-43.wav](../../out/findings/F58/clips/093818-api-43.wav) |
| N-8 | mr-IN | या जून 15 लोक गेले. | none | या पंधरा जून लोक गेले | [093818-api-44.wav](../../out/findings/F58/clips/093818-api-44.wav) |
| N-8 | mr-IN | गेल्या मार्चमध्ये वीस लोक आले. | none | गेल्या मार्चमध्ये वीस लोक आले | [093818-api-45.wav](../../out/findings/F58/clips/093818-api-45.wav) |
| N-3 | en-IN | In March 20% of loans failed. | none | In twentieth March of loans failed. | [094700-api-13.wav](../../out/findings/F58/clips/094700-api-13.wav) |
| N-3 | en-IN | In June 5 lakh voters came. | none | In fifth June, lakh voters came. | [094700-api-14.wav](../../out/findings/F58/clips/094700-api-14.wav) |
| N-3 | en-IN | In May 10,000 cases were found. | none | In tenth May zero zero zero cases were found | [094700-api-15.wav](../../out/findings/F58/clips/094700-api-15.wav) |
| N-3 | en-IN | In March 45 people died here. | none | In March forty-five people died here. | [094700-api-16.wav](../../out/findings/F58/clips/094700-api-16.wav) |
| N-3 | en-IN | In March 5.5 lakh people came. | none | In fifth March, that five lakh people came. | [094700-api-17.wav](../../out/findings/F58/clips/094700-api-17.wav) |
| N-3 | en-IN | In Sept 12 trains were late. | none | In sept twelve, trains were late. | [094700-api-18.wav](../../out/findings/F58/clips/094700-api-18.wav) |
| N-4 | en-IN | In March, 20% of loans failed. | none | In March, twenty percent of loans failed. | [094700-api-25.wav](../../out/findings/F58/clips/094700-api-25.wav) |
| N-5 | gu-IN | ગયા માર્ચ 20 લોકો આવ્યા. | none | ગયા વીસ માર્ચ લોકો આવ્યા | [094700-api-26.wav](../../out/findings/F58/clips/094700-api-26.wav) |
| N-5 | gu-IN | આ જૂન 15 લોકો ગયા. | none | આ પંદર જૂન લોકો ગયા | [094700-api-27.wav](../../out/findings/F58/clips/094700-api-27.wav) |
| N-5 | gu-IN | ગયા માર્ચમાં વીસ લોકો આવ્યા. | none | ગયા માર્ચમાં વીસ લોકો આવ્યા | [094700-api-28.wav](../../out/findings/F58/clips/094700-api-28.wav) |
| N-6 | pa-IN | ਪਿਛਲੇ ਮਾਰਚ 20 ਲੋਕ ਆਏ। | none | ਪਿਛਲੇ ਵੀਹ ਮਾਰਚ ਲੋਕ ਆਏ। | [094700-api-29.wav](../../out/findings/F58/clips/094700-api-29.wav) |
| N-6 | pa-IN | ਇਸ ਜੂਨ 15 ਲੋਕ ਗਏ। | none | ਇਸ ਪੰਦਰਾਂ ਜੂਨ ਲੋਕ ਗਏ। | [094700-api-30.wav](../../out/findings/F58/clips/094700-api-30.wav) |
| N-6 | pa-IN | ਪਿਛਲੇ ਮਾਰਚ ਵਿੱਚ ਵੀਹ ਲੋਕ ਆਏ। | none | ਪਿਛਲੇ ਮਾਰਚ ਵਿੱਚ ਵੀਹ ਲੋਕ ਆਏ | [094700-api-31.wav](../../out/findings/F58/clips/094700-api-31.wav) |
| N-7 | kn-IN | ಕಳೆದ ಮಾರ್ಚ್ 20 ಜನರು ಬಂದರು. | none | ಕಳೆದ ಮಾರ್ಚ್ ಇಪ್ಪತ್ತು ಜನರು ಬಂದರು | [094700-api-35.wav](../../out/findings/F58/clips/094700-api-35.wav) |
| N-7 | kn-IN | ಈ ಜೂನ್ 15 ಜನರು ಹೋದರು. | none | ಈ ಜೂನ್ ಹದಿನೈದು ಜನರು ಹೋದರು | [094700-api-36.wav](../../out/findings/F58/clips/094700-api-36.wav) |
| N-7 | kn-IN | ಕಳೆದ ಮಾರ್ಚ್‌ನಲ್ಲಿ ಇಪ್ಪತ್ತು ಜನರು ಬಂದರು. | none | ಕಳೆದ ಮಾರ್ಚ್ನಲ್ಲಿ ಇಪ್ಪತ್ತು ಜನರು ಬಂದರು | [094700-api-37.wav](../../out/findings/F58/clips/094700-api-37.wav) |
| N-8 | ml-IN | കഴിഞ്ഞ മാർച്ച് 20 പേർ വന്നു. | none | കഴിഞ്ഞ മാർച്ച് ഇരുപത് പേർ വന്നു | [094700-api-38.wav](../../out/findings/F58/clips/094700-api-38.wav) |
| N-8 | ml-IN | ഈ ജൂൺ 15 പേർ പോയി. | none | ഈ ജൂൺ പതിനഞ്ച് പേർ പോയി | [094700-api-39.wav](../../out/findings/F58/clips/094700-api-39.wav) |
| N-8 | ml-IN | കഴിഞ്ഞ മാർച്ചിൽ ഇരുപത് പേർ വന്നു. | none | കഴിഞ്ഞ മാർച്ചിൽ ഇരുപത് പേർ വന്നു | [094700-api-40.wav](../../out/findings/F58/clips/094700-api-40.wav) |
| N-9 | od-IN | ଗତ ମାର୍ଚ୍ଚ 20 ଜଣ ଆସିଥିଲେ। | none | ଗତ କୋଡ଼ିଏ ମାର୍ଚ୍ଚ ଜଣେ ଆସିଥିଲେ | [094700-api-41.wav](../../out/findings/F58/clips/094700-api-41.wav) |
| N-9 | od-IN | ଏହି ଜୁନ 15 ଜଣ ଗଲେ। | none | ଏହି ପନ୍ଦର ଜୁନ୍ ଜଣ ଗଲେ | [094700-api-42.wav](../../out/findings/F58/clips/094700-api-42.wav) |
| N-9 | od-IN | ଗତ ମାର୍ଚ୍ଚରେ କୋଡ଼ିଏ ଜଣ ଆସିଥିଲେ। | none | ଗତ ମାର୍ଚ୍ଚରେ କୋଡ଼ିଏ ଜଣ ଆସିଥିଲେ। | [094700-api-43.wav](../../out/findings/F58/clips/094700-api-43.wav) |
| N-22 | en-IN | In June 15,000 homes lost power. | none | In fifteen June zero zero zero homes lost power | [140656-api-133.wav](../../out/findings/F58/clips/140656-api-133.wav) |
| N-22 | en-IN | In March 20,500 people died. | none | In twentieth March five hundred people died. | [140656-api-134.wav](../../out/findings/F58/clips/140656-api-134.wav) |
| N-22 | en-IN | In May 5,00,000 votes came. | none | In fifth May, zero votes came. | [140656-api-135.wav](../../out/findings/F58/clips/140656-api-135.wav) |
| N-22 | en-IN | In June 15,000 homes lost power. | none | In fifteenth June zero zero zero homes lost power | [140656-api-136.wav](../../out/findings/F58/clips/140656-api-136.wav) |
| N-22 | en-IN | In March 20,500 people died. | none | In twentieth March, five hundred people died. | [140656-api-137.wav](../../out/findings/F58/clips/140656-api-137.wav) |
| N-22 | en-IN | In May 5,00,000 votes came. | none | In fifth May, zero votes came. | [140656-api-138.wav](../../out/findings/F58/clips/140656-api-138.wav) |
| N-23 | hi-IN | इस मई 10,000 लोग आए। | none | इस दस मई शून्य शून्य शून्य लोग आए। | [140656-api-139.wav](../../out/findings/F58/clips/140656-api-139.wav) |
| N-23 | hi-IN | इस जून 5 लाख लोग आए। | none | इस पाँच जून लाख लोग आए। | [140656-api-140.wav](../../out/findings/F58/clips/140656-api-140.wav) |
| N-23 | hi-IN | इस मार्च 20% लोन डूबे। | none | इस बीस मार्च लोन डूबे। | [140656-api-141.wav](../../out/findings/F58/clips/140656-api-141.wav) |
| N-24 | bn-IN | এই মে 10,000 লোক এসেছেন। | none | এই দশ মে শূন্য শূন্য শূন্য লোক এসেছেন | [140656-api-145.wav](../../out/findings/F58/clips/140656-api-145.wav) |
| N-24 | bn-IN | এই জুন 5 লাখ লোক এসেছেন। | none | এই পাঁচ জুন লাখ লোক এসেছেন | [140656-api-146.wav](../../out/findings/F58/clips/140656-api-146.wav) |
| N-25 | mr-IN | या मे 10,000 लोक आले. | none | या दहा मे शून्य शून्य शून्य लोक आले | [140656-api-149.wav](../../out/findings/F58/clips/140656-api-149.wav) |
| N-25 | mr-IN | या जून 5 लाख लोक आले. | none | या पाच जून लाख लोक आले | [140656-api-150.wav](../../out/findings/F58/clips/140656-api-150.wav) |
| N-26 | gu-IN | આ મે 10,000 લોકો આવ્યા. | none | આ મે દસ હજાર લોકો આવ્યા | [140656-api-151.wav](../../out/findings/F58/clips/140656-api-151.wav) |
| N-26 | gu-IN | આ જૂન 5 લાખ લોકો આવ્યા. | none | આ પાંચ જૂન લાખ લોકો આવ્યા | [140656-api-152.wav](../../out/findings/F58/clips/140656-api-152.wav) |
| N-27 | pa-IN | ਇਸ ਮਈ 10,000 ਲੋਕ ਆਏ। | none | ਇਸ ਦਸ ਮਈ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਲੋਕ ਆਏ। | [140656-api-153.wav](../../out/findings/F58/clips/140656-api-153.wav) |
| N-27 | pa-IN | ਇਸ ਜੂਨ 5 ਲੱਖ ਲੋਕ ਆਏ। | none | ਇਸ ਪੰਜ ਜੂਨ ਲੱਖ ਲੋਕ ਆਏ। | [140656-api-154.wav](../../out/findings/F58/clips/140656-api-154.wav) |
| N-28 | od-IN | ଏହି ମେ 10,000 ଲୋକ ଆସିଥିଲେ। | none | ଏହି ମେ ଦଶ ହଜାର ଲୋକ ଆସିଥିଲେ | [140656-api-157.wav](../../out/findings/F58/clips/140656-api-157.wav) |
| N-28 | od-IN | ଏହି ଜୁନ 5 ଲକ୍ଷ ଲୋକ ଆସିଥିଲେ। | none | ଏଇ ପାଞ୍ଚ ଜୁନ୍ ଲକ୍ଷ ଲୋକ ଆସିଥିଲେ | [140656-api-158.wav](../../out/findings/F58/clips/140656-api-158.wav) |
| N-15 | en-IN | In Dec 5 lakh people came. | none | In fifth December, lakh people came. | [141706-api-46.wav](../../out/findings/F58/clips/141706-api-46.wav) |
| N-15 | en-IN | In Jan 20 people died. | none | In twentieth January, people died. | [141706-api-47.wav](../../out/findings/F58/clips/141706-api-47.wav) |
| N-15 | en-IN | See you in May. 5 seats are left. | none | See you in May five seats are left | [141706-api-48.wav](../../out/findings/F58/clips/141706-api-48.wav) |
| N-15 | en-IN | Closed in March 20 people waited. | none | Closed in March. Twenty people waited. | [141706-api-49.wav](../../out/findings/F58/clips/141706-api-49.wav) |
| N-15 | en-IN | In June 40 people died. | none | In June forty people died. | [141706-api-50.wav](../../out/findings/F58/clips/141706-api-50.wav) |
| N-15 | en-IN | In May 10th graders sat the exam. | none | In tenth May graders sat the exam. | [141706-api-51.wav](../../out/findings/F58/clips/141706-api-51.wav) |
| N-16 | en-IN | In December, 5 lakh people came. | none | In December five lakh people came. | [141706-api-52.wav](../../out/findings/F58/clips/141706-api-52.wav) |
| N-17 | en-IN | In March ₹20 crore was lost. | none | In March, twenty crore rupees was lost. | [141706-api-53.wav](../../out/findings/F58/clips/141706-api-53.wav) |
| N-17 | en-IN | In June 30 mm of rain fell. | none | In thirtieth June of rain fell. | [141706-api-54.wav](../../out/findings/F58/clips/141706-api-54.wav) |
| N-17 | en-IN | In May 12 noon is very hot. | none | In twelfth May, noon is very hot. | [141706-api-55.wav](../../out/findings/F58/clips/141706-api-55.wav) |
| N-17 | en-IN | In June 3.5 inches of rain fell. | none | In third June, do five inches of rain fell. | [141706-api-56.wav](../../out/findings/F58/clips/141706-api-56.wav) |
| N-17 | en-IN | By March 31 villages had power. | none | By thirty first March, villages had power. | [141706-api-57.wav](../../out/findings/F58/clips/141706-api-57.wav) |
| N-17 | en-IN | Ask June 10 questions. | none | Ask tenth June questions | [141706-api-58.wav](../../out/findings/F58/clips/141706-api-58.wav) |
| N-18 | en-IN | In June, 30 mm of rain fell. | none | In June thirty millimeter of rain fell. | [141706-api-65.wav](../../out/findings/F58/clips/141706-api-65.wav) |
| N-19 | hi-IN | इस मार्च 20,500 लोग मरे। | none | इस बीस मार्च पाँच सौ लोग मरे। | [141706-api-66.wav](../../out/findings/F58/clips/141706-api-66.wav) |
| N-19 | hi-IN | इस जून 5,00,000 वोट पड़े। | none | इस पाँच जून शून्य वोट पड़े। | [141706-api-67.wav](../../out/findings/F58/clips/141706-api-67.wav) |
| N-19 | hi-IN | इस मार्च 20,500 लोग मरे। | none | इस बीस मार्च पाँच सौ लोग मरे। | [141706-api-68.wav](../../out/findings/F58/clips/141706-api-68.wav) |
| N-19 | hi-IN | इस जून 5,00,000 वोट पड़े। | none | इस पाँच जून शून्य वोट पड़े। | [141706-api-69.wav](../../out/findings/F58/clips/141706-api-69.wav) |
| N-20 | bn-IN | এই মার্চ 20,500 জন মারা গেছেন। | none | এই বিশ মার্চ পাঁচশো জন মারা গেছেন | [141706-api-74.wav](../../out/findings/F58/clips/141706-api-74.wav) |
| N-20 | bn-IN | এই জুন 5,00,000 ভোট পড়েছে। | none | এই পাঁচ জুন শূন্য ভোট পড়েছে | [141706-api-75.wav](../../out/findings/F58/clips/141706-api-75.wav) |
| N-20 | bn-IN | এই মার্চ 20,500 জন মারা গেছেন। | none | এই বিশ মার্চ পাঁচশো জন মারা গেছেন | [141706-api-76.wav](../../out/findings/F58/clips/141706-api-76.wav) |
| N-20 | bn-IN | এই জুন 5,00,000 ভোট পড়েছে। | none | এই পাঁচ জুন শূন্য ভোট পড়েছে | [141706-api-77.wav](../../out/findings/F58/clips/141706-api-77.wav) |
| N-21 | mr-IN | या मार्च 20,500 लोक आले. | none | या वीस मार्च पाचशे लोक आले | [141706-api-78.wav](../../out/findings/F58/clips/141706-api-78.wav) |
| N-21 | mr-IN | या जून 5,00,000 मते पडली. | none | या पाच जून शून्य मते पडली | [141706-api-79.wav](../../out/findings/F58/clips/141706-api-79.wav) |
| N-21 | mr-IN | या मार्च 20,500 लोक आले. | none | या वीस मार्च पाचशे लोक आले | [141706-api-80.wav](../../out/findings/F58/clips/141706-api-80.wav) |
| N-21 | mr-IN | या जून 5,00,000 मते पडली. | none | या पाच जून शून्य मते पडली | [141706-api-81.wav](../../out/findings/F58/clips/141706-api-81.wav) |
| N-22 | gu-IN | આ માર્ચ 20,500 લોકો આવ્યા. | none | આ વીસ માર્ચ પાંચ સો લોકો આવ્યા | [141706-api-82.wav](../../out/findings/F58/clips/141706-api-82.wav) |
| N-22 | gu-IN | આ જૂન 5,00,000 મત પડ્યા. | none | આ પાંચ જૂન શૂન્ય મત પડ્યા | [141706-api-83.wav](../../out/findings/F58/clips/141706-api-83.wav) |
| N-22 | gu-IN | આ માર્ચ 20,500 લોકો આવ્યા. | none | આ વીસ માર્ચ પાંચસો લોકો આવ્યા | [141706-api-84.wav](../../out/findings/F58/clips/141706-api-84.wav) |
| N-22 | gu-IN | આ જૂન 5,00,000 મત પડ્યા. | none | આ પાંચ જૂન શૂન્ય મત પડ્યા | [141706-api-85.wav](../../out/findings/F58/clips/141706-api-85.wav) |
| N-23 | pa-IN | ਇਸ ਮਾਰਚ 20,500 ਲੋਕ ਆਏ। | none | ਇਸ ਵੀਹ ਮਾਰਚ ਪੰਜ ਸੌ ਲੋਕ ਆਏ। | [141706-api-86.wav](../../out/findings/F58/clips/141706-api-86.wav) |
| N-23 | pa-IN | ਇਸ ਜੂਨ 5,00,000 ਵੋਟਾਂ ਪਈਆਂ। | none | ਇਸ ਪੰਜ ਜੂਨ ਸਿਫਰ ਵੋਟਾਂ ਪਈਆਂ। | [141706-api-87.wav](../../out/findings/F58/clips/141706-api-87.wav) |
| N-23 | pa-IN | ਇਸ ਮਾਰਚ 20,500 ਲੋਕ ਆਏ। | none | ਇਸ ਵੀਹ ਮਾਰਚ ਪੰਜ ਸੌ ਲੋਕ ਆਏ। | [141706-api-88.wav](../../out/findings/F58/clips/141706-api-88.wav) |
| N-23 | pa-IN | ਇਸ ਜੂਨ 5,00,000 ਵੋਟਾਂ ਪਈਆਂ। | none | ਇਸ ਪੰਜ ਜੂਨ ਸਿਫ਼ਰ ਵੋਟਾਂ ਪਈਆਂ | [141706-api-89.wav](../../out/findings/F58/clips/141706-api-89.wav) |
| N-24 | od-IN | ଏହି ମାର୍ଚ୍ଚ 20,500 ଲୋକ ଆସିଥିଲେ। | none | ଏଇ କୋଡ଼ିଏ ମାର୍ଚ୍ଚ ପାଞ୍ଚଶହ ଲୋକ ଆସିଥିଲେ | [141706-api-90.wav](../../out/findings/F58/clips/141706-api-90.wav) |
| N-24 | od-IN | ଏହି ଜୁନ 5,00,000 ଭୋଟ ପଡ଼ିଲା। | none | ଏହି ପାଞ୍ଚ ଜୁନ୍ ଶୂନ୍ୟ ଭୋଟ୍ ପଡ଼ିଲା। | [141706-api-91.wav](../../out/findings/F58/clips/141706-api-91.wav) |
| N-24 | od-IN | ଏହି ମାର୍ଚ୍ଚ 20,500 ଲୋକ ଆସିଥିଲେ। | none | ଏହି କୋଡ଼ିଏ ମାର୍ଚ୍ଚ ପାଞ୍ଚଶହ ଲୋକ ଆସିଥିଲେ | [141706-api-92.wav](../../out/findings/F58/clips/141706-api-92.wav) |
| N-24 | od-IN | ଏହି ଜୁନ 5,00,000 ଭୋଟ ପଡ଼ିଲା। | none | ଏହି ପାଞ୍ଚ ଜୁନ୍ ଶୂନ୍ୟ ଭୋଟ୍ ପଡ଼ିଲା | [141706-api-93.wav](../../out/findings/F58/clips/141706-api-93.wav) |

## F59. The verbs may and march next to a number become a date: 12 may die is twelfth May die

**Severity: Critical.** 'Of the 40 hurt, 12 may die' is said as 'twelveth May die', 'Only 3 may enter the ward' as 'Only third may enter', 'They march 10 km a day' as 'The tenth March K M a day'. English, two voices.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517298528-1` (2026-12-29-093818-api-live), `skill-1798517820983-1` (2026-12-29-094700-api-live). Every request and reply: [F59/evidence.json](F59/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-9 | en-IN | Put 5 in each bag. | none | Put five in each bag. | [093226-api-41.wav](../../out/findings/F59/clips/093226-api-41.wav) |
| N-9 | en-IN | Only 10 in total came. | none | Only ten in total came. | [093226-api-42.wav](../../out/findings/F59/clips/093226-api-42.wav) |
| N-9 | en-IN | March 5 km to the camp. | none | fifth march k m to the camp | [093226-api-43.wav](../../out/findings/F59/clips/093226-api-43.wav) |
| N-9 | en-IN | May 5 people come in? | none | fifth may people come in | [093226-api-44.wav](../../out/findings/F59/clips/093226-api-44.wav) |
| N-9 | en-IN | We sat 5 minutes there. | none | We sat five minutes there. | [093226-api-45.wav](../../out/findings/F59/clips/093226-api-45.wav) |
| N-9 | en-IN | Take 2 at 5 and 5 at 2. | none | Take two at five and five at two | [093226-api-46.wav](../../out/findings/F59/clips/093226-api-46.wav) |
| N-2 | en-IN | May 3 of us come in? | none | Third May, of us come in. | [093818-api-13.wav](../../out/findings/F59/clips/093818-api-13.wav) |
| N-2 | en-IN | They march 10 km a day. | none | The tenth March K M a day. | [093818-api-14.wav](../../out/findings/F59/clips/093818-api-14.wav) |
| N-2 | en-IN | You may 2 times press it. | none | You second May, Times, Press it. | [093818-api-15.wav](../../out/findings/F59/clips/093818-api-15.wav) |
| N-2 | en-IN | May 3 of us come in? | none | Third May of Us Come In | [093818-api-16.wav](../../out/findings/F59/clips/093818-api-16.wav) |
| N-2 | en-IN | They march 10 km a day. | none | They tenth March K M A Day | [093818-api-17.wav](../../out/findings/F59/clips/093818-api-17.wav) |
| N-2 | en-IN | You may 2 times press it. | none | You second me? Times, press it. | [093818-api-18.wav](../../out/findings/F59/clips/093818-api-18.wav) |
| N-1 | en-IN | Only 3 may enter the ward. | none | Only third may enter the ward. | [094700-api-1.wav](../../out/findings/F59/clips/094700-api-1.wav) |
| N-1 | en-IN | Of the 40 hurt, 12 may die. | none | Of the forty hurt twelveth May die | [094700-api-2.wav](../../out/findings/F59/clips/094700-api-2.wav) |
| N-1 | en-IN | The next 5 march to the gate. | none | The next fifth March to the gate. | [094700-api-3.wav](../../out/findings/F59/clips/094700-api-3.wav) |
| N-1 | en-IN | Only 3 may enter the ward. | none | Only third may enter the ward. | [094700-api-4.wav](../../out/findings/F59/clips/094700-api-4.wav) |
| N-1 | en-IN | Of the 40 hurt, 12 may die. | none | Of the forty hurt twelveth May die | [094700-api-5.wav](../../out/findings/F59/clips/094700-api-5.wav) |
| N-1 | en-IN | The next 5 march to the gate. | none | The next fifth March, to the gate. | [094700-api-6.wav](../../out/findings/F59/clips/094700-api-6.wav) |

## F60. A price range spells out R U P E E S and reads the second price digit by digit

**Severity: Critical.** 'Rent is ₹8,000-12,000' is said as 'eight thousand R U P E E S one two zero zero zero', '₹10-12 lakh' as 'ten R U P E E S one two lakh', '$10-20' as 'ten U S D O L L A R S two zero'. '₹500-₹2000' loses the 'to'. All 11 languages, two voices (Tamil: one voice), repeated. Bengali with টাকা after the range says the second price right. '₹500 to 800' is right.

Source runs: `skill-1798517298528-1` (2026-12-29-093818-api-live), `skill-1798517820983-1` (2026-12-29-094700-api-live), `skill-1798533416438-1` (2026-12-29-140656-api-live), `skill-1798534026019-1` (2026-12-29-141706-api-live), `skill-1798534514533-1` (2026-12-29-142514-api-live). Every request and reply: [F60/evidence.json](F60/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-37 | en-IN | The fund has $3bn now. | none | The fund has three US dollars B N now. | [093818-api-198.wav](../../out/findings/F60/clips/093818-api-198.wav) |
| N-37 | en-IN | It costs US$50 now. | none | It costs US fifty US dollars now. | [093818-api-199.wav](../../out/findings/F60/clips/093818-api-199.wav) |
| N-37 | en-IN | It costs ₹500-₹1000 now. | none | It costs five hundred rupees one thousand rupees now. | [093818-api-200.wav](../../out/findings/F60/clips/093818-api-200.wav) |
| N-37 | en-IN | Pay ₹10-15 lakh now. | none | Pay ten R U P s one five lakh now | [093818-api-201.wav](../../out/findings/F60/clips/093818-api-201.wav) |
| N-37 | en-IN | Rent is ₹8,000-10,000 now. | none | Trent is eight thousand r u p e e s one zero zero zero zero now | [093818-api-202.wav](../../out/findings/F60/clips/093818-api-202.wav) |
| N-37 | en-IN | It costs $2.5bn. | none | It costs two point five US dollars B N | [093818-api-203.wav](../../out/findings/F60/clips/093818-api-203.wav) |
| N-18 | en-IN | Rent is ₹8,000-12,000 here. | none | Trent is eight thousand r u p e e s one two zero zero zero here | [094700-api-86.wav](../../out/findings/F60/clips/094700-api-86.wav) |
| N-18 | en-IN | The fine is ₹500-₹2000 now. | none | The fine is five hundred rupees two thousand rupees now. | [094700-api-87.wav](../../out/findings/F60/clips/094700-api-87.wav) |
| N-18 | en-IN | Salary is ₹10-12 lakh here. | none | Salary is ten r u p e e s one two lakh here | [094700-api-88.wav](../../out/findings/F60/clips/094700-api-88.wav) |
| N-18 | en-IN | Rent is ₹8,000-12,000 here. | none | Trent is eight thousand R U P E E Z one two zero zero zero here. | [094700-api-89.wav](../../out/findings/F60/clips/094700-api-89.wav) |
| N-18 | en-IN | The fine is ₹500-₹2000 now. | none | The fine is five hundred rupees two thousand rupees now. | [094700-api-90.wav](../../out/findings/F60/clips/094700-api-90.wav) |
| N-18 | en-IN | Salary is ₹10-12 lakh here. | none | Salary is ten R U P E S one two lakh here. | [094700-api-91.wav](../../out/findings/F60/clips/094700-api-91.wav) |
| N-19 | hi-IN | किराया ₹8,000-12,000 है। | none | किराया आठ हज़ार आर यू पी ई ई वन टू शून्य शून्य शून्य है। | [094700-api-98.wav](../../out/findings/F60/clips/094700-api-98.wav) |
| N-19 | hi-IN | जुर्माना ₹500-₹2000 है। | none | जुर्माना पाँच सौ रुपये दो हज़ार रुपये है। | [094700-api-99.wav](../../out/findings/F60/clips/094700-api-99.wav) |
| N-19 | hi-IN | वेतन ₹10-12 लाख है। | none | वेतन दस आर यू पी ई एस वन टू लाख है। | [094700-api-100.wav](../../out/findings/F60/clips/094700-api-100.wav) |
| N-20 | ta-IN | வாடகை ₹8,000-12,000 ஆகும். | none | வாடகை எட்டாயிரம் ஆர் யு பி இ இ எஸ் ஒன் டூ பூஜ்ஜியம் பூஜ்ஜியம் ஆகும் | [094700-api-104.wav](../../out/findings/F60/clips/094700-api-104.wav) |
| N-20 | ta-IN | அபராதம் ₹500-₹2000 ஆகும். | none | அபராதம் ஐநூறு ருபீஸ் இரண்டாயிரம் ருபீஸ் ஆகும் | [094700-api-105.wav](../../out/findings/F60/clips/094700-api-105.wav) |
| N-20 | ta-IN | சம்பளம் ₹10-12 லட்சம். | none | சம்பளம் பத்து ஆர் யு பி இ எஸ் ஒன் டூ லட்சம் | [094700-api-106.wav](../../out/findings/F60/clips/094700-api-106.wav) |
| N-21 | te-IN | అద్దె ₹8,000-12,000 ఉంది. | none | అద్దె ఎనిమిది వేలు ఆర్ యు పి ఈ ఈ ఈస్ వన్ టూ సున్నా సున్నా సున్నా ఉంది | [094700-api-110.wav](../../out/findings/F60/clips/094700-api-110.wav) |
| N-21 | te-IN | జరిమానా ₹500-₹2000 ఉంది. | none | జరిమానా ఐదు వందలు రూపీస్ రెండు వేలు రూపీస్ ఉంది | [094700-api-111.wav](../../out/findings/F60/clips/094700-api-111.wav) |
| N-21 | te-IN | జీతం ₹10-12 లక్షలు. | none | జీతం పది ఆర్ యు పి ఈ పి ఈ ఎస్ వన్ టూ లక్షలు | [094700-api-112.wav](../../out/findings/F60/clips/094700-api-112.wav) |
| N-22 | bn-IN | ভাড়া ₹8,000-12,000 টাকা। | none | ভাড়া আট হাজার রুপিজ বারো হাজার টাকা | [094700-api-116.wav](../../out/findings/F60/clips/094700-api-116.wav) |
| N-22 | bn-IN | জরিমানা ₹500-₹2000 হবে। | none | জরিমানা পাঁচশো রুপিস দুই হাজার রুপিস হবে | [094700-api-117.wav](../../out/findings/F60/clips/094700-api-117.wav) |
| N-22 | bn-IN | বেতন ₹10-12 লাখ। | none | বেতন দশ আর ইউ পি ই এস ওয়ান টু লাখ। | [094700-api-118.wav](../../out/findings/F60/clips/094700-api-118.wav) |
| N-23 | mr-IN | भाडे ₹8,000-12,000 आहे. | none | भाडे आठ हजार आर यू पी ई एस वन टू शून्य शून्य शून्य आहे | [094700-api-122.wav](../../out/findings/F60/clips/094700-api-122.wav) |
| N-23 | mr-IN | दंड ₹500-₹2000 आहे. | none | दंड पाचशे रुपीज दोन हजार रुपीज आहे | [094700-api-123.wav](../../out/findings/F60/clips/094700-api-123.wav) |
| N-23 | mr-IN | पगार ₹10-12 लाख आहे. | none | पगार दहा रूपी ई ई एस वन टू लाख हाय | [094700-api-124.wav](../../out/findings/F60/clips/094700-api-124.wav) |
| N-24 | kn-IN | ಬಾಡಿಗೆ ₹8,000-12,000 ಇದೆ. | none | ಬಾಡಿಗೆ ಎಂಟು ಸಾವಿರದ ಆರ್ ಯು ಪಿ ಸ ಒನ್ ಟು ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಇದೆ | [094700-api-128.wav](../../out/findings/F60/clips/094700-api-128.wav) |
| N-24 | kn-IN | ದಂಡ ₹500-₹2000 ಇದೆ. | none | ದಂಡ ಐನೂರು ರುಪೀಸ್ ಎರಡು ಸಾವಿರದ ರುಪೀಸ್ ಇದೆ | [094700-api-129.wav](../../out/findings/F60/clips/094700-api-129.wav) |
| N-24 | kn-IN | ಸಂಬಳ ₹10-12 ಲಕ್ಷ. | none | ಸಂಬಳ ಹತ್ತು ಆರ್ ಯು ಪಿ ಇ ಎಸ್ ಒನ್ ಟು ಲಕ್ಷಸ್ | [094700-api-130.wav](../../out/findings/F60/clips/094700-api-130.wav) |
| N-12 | gu-IN | ભાડું ₹8,000-12,000 છે. | none | ભાડું આઠ હજાર આર યુ પી ઈ ઈ ઈ એસ વન ટુ શૂન્ય શૂન્ય છે | [140656-api-86.wav](../../out/findings/F60/clips/140656-api-86.wav) |
| N-12 | gu-IN | પગાર ₹10-12 લાખ છે. | none | પગાર દસ આર યુ પી ઈ ઈ એસ વન ટુ લાખ છે | [140656-api-87.wav](../../out/findings/F60/clips/140656-api-87.wav) |
| N-13 | pa-IN | ਕਿਰਾਇਆ ₹8,000-12,000 ਹੈ। | none | ਕਿਰਾਇਆ ਅੱਠ ਹਜ਼ਾਰ ਆਰ ਯੂ ਪੀ ਈ ਏ ਐਸ ਵਨ ਟੂ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਹੈ। | [140656-api-90.wav](../../out/findings/F60/clips/140656-api-90.wav) |
| N-13 | pa-IN | ਤਨਖਾਹ ₹10-12 ਲੱਖ ਹੈ। | none | ਤਨਖਾਹ ਦਸ ਆਰ ਯੂ ਪੀ ਈ ਈ ਐਸ ਵਨ ਟੂ ਲੱਖ ਹੈ। | [140656-api-91.wav](../../out/findings/F60/clips/140656-api-91.wav) |
| N-14 | ml-IN | വാടക ₹8,000-12,000 ആണ്. | none | വാടക എട്ടായിരം ആർ യു പി ഇ എസ് വൺ ടു പൂജ്യം പൂജ്യം പൂജ്യം ആണ് | [140656-api-94.wav](../../out/findings/F60/clips/140656-api-94.wav) |
| N-14 | ml-IN | ശമ്പളം ₹10-12 ലക്ഷം. | none | ശമ്പളം പത്ത് ആർ യു പി ഇ ഇ എസ് വൺ ടു ലക്ഷം | [140656-api-95.wav](../../out/findings/F60/clips/140656-api-95.wav) |
| N-15 | od-IN | ଭଡ଼ା ₹8,000-12,000 ଅଟେ। | none | ଭଡ଼ା ଆଠ ହଜାର ଆର୍ ୟୁ ପି ଇ ଏସ୍ ୱାନ୍ ଟୁ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଅଟେ | [140656-api-98.wav](../../out/findings/F60/clips/140656-api-98.wav) |
| N-15 | od-IN | ଦରମା ₹10-12 ଲକ୍ଷ। | none | ଧର୍ମା ଦଶ ଆର୍ ୟୁ ପି ଇ ଇ ଏସ୍ ୱାନ୍ ଟୁ ଲକ୍ଷ | [140656-api-99.wav](../../out/findings/F60/clips/140656-api-99.wav) |
| N-17 | en-IN | The fine is Rs 500-800 now. | none | The fine is five hundred R U B E S eight zero zero now | [140656-api-108.wav](../../out/findings/F60/clips/140656-api-108.wav) |
| N-17 | en-IN | The fine is Rs. 500-800 now. | none | The fine is five hundred R U P E S eight zero zero now | [140656-api-109.wav](../../out/findings/F60/clips/140656-api-109.wav) |
| N-17 | en-IN | The fine is ₹500 - 800 now. | none | The fine is five hundred rupees eight hundred now. | [140656-api-110.wav](../../out/findings/F60/clips/140656-api-110.wav) |
| N-17 | en-IN | The fine is ₹500 to 800 now. | none | The fine is five hundred rupees to eight hundred now. | [140656-api-111.wav](../../out/findings/F60/clips/140656-api-111.wav) |
| N-17 | en-IN | Tickets cost $10-20 now. | none | Tickets cost ten U S D O L L A S two zero now | [140656-api-112.wav](../../out/findings/F60/clips/140656-api-112.wav) |
| N-17 | en-IN | Homes cost ₹1.5-2 crore. | none | Homes cost one point five R U P E S two crore | [140656-api-113.wav](../../out/findings/F60/clips/140656-api-113.wav) |
| N-18 | en-IN | The fine is five hundred to eight hundred rupees now. | none | The fine is five hundred to eight hundred rupees now. | [140656-api-120.wav](../../out/findings/F60/clips/140656-api-120.wav) |
| N-35 | hi-IN | किराया ₹15,000-20,000 है। | none | किराया पंद्रह हज़ार आर यू पी ई ई पी जी टी ज़ीरो शून्य शून्य शून्य है। | [141706-api-131.wav](../../out/findings/F60/clips/141706-api-131.wav) |
| N-36 | ta-IN | வாடகை ₹15,000-20,000 ஆகும். | none | வாடகை பதினைந்தாயிரம் ஆர் யு பி இ இ ஈ டூ ஜீரோ பூஜ்ஜியம் பூஜ்ஜியம் ஆகும் | [141706-api-132.wav](../../out/findings/F60/clips/141706-api-132.wav) |
| N-37 | te-IN | అద్దె ₹15,000-20,000 ఉంది. | none | అద్దె పదిహేను వేలు ఆర్ యు పి ఈ సి టూ జీరో సున్నా సున్నా సున్నా ఉంది | [141706-api-133.wav](../../out/findings/F60/clips/141706-api-133.wav) |
| N-38 | bn-IN | ভাড়া ₹15,000-20,000 হবে। | none | ভাড়া পনেরো হাজার আর ইউ পি ই এস টু জিরো শূন্য শূন্য শূন্য হবে। | [141706-api-135.wav](../../out/findings/F60/clips/141706-api-135.wav) |
| N-39 | mr-IN | भाडे ₹15,000-20,000 आहे. | none | भाडे पंधरा हजार आर यू पी ई एस टू झिरो शून्य शून्य शून्य आहे | [141706-api-137.wav](../../out/findings/F60/clips/141706-api-137.wav) |
| N-40 | kn-IN | ಬಾಡಿಗೆ ₹15,000-20,000 ಇದೆ. | none | ಬಾಡಿಗೆ ಹದಿನೈದು ಸಾವಿರದ ಆರ್ ಯು ಪಿ ಇ ಇ ಇ ಟು ಝೀರೋ ಸೊನ್ನೆ ಸೊನ್ನೆ ಸೊನ್ನೆ ಇದೆ | [141706-api-139.wav](../../out/findings/F60/clips/141706-api-139.wav) |
| N-41 | gu-IN | ભાડું ₹15,000-20,000 છે. | none | ભાડું પંદર હજાર આર યુ પી ઈ એસ ટુ ઝીરો શૂન્ય શૂન્ય શૂન્ય છે | [141706-api-141.wav](../../out/findings/F60/clips/141706-api-141.wav) |
| N-42 | pa-IN | ਕਿਰਾਇਆ ₹15,000-20,000 ਹੈ। | none | ਕਿਰਾਇਆ ਪੰਦਰਾਂ ਹਜ਼ਾਰ ਆਰ ਯੂ ਪੀ ਈ ਈ ਐਸ ਟੂ ਜ਼ੀਰੋ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਸਿਫ਼ਰ ਹੈ। | [141706-api-143.wav](../../out/findings/F60/clips/141706-api-143.wav) |
| N-43 | ml-IN | വാടക ₹15,000-20,000 ആണ്. | none | വാടക പതിനഞ്ചായിരം ആർ യു പി ഇ എസ് ടു സീറോ പൂജ്യം പൂജ്യം പൂജ്യമാണ് | [141706-api-145.wav](../../out/findings/F60/clips/141706-api-145.wav) |
| N-44 | od-IN | ଭଡ଼ା ₹15,000-20,000 ଅଟେ। | none | ଭଡ଼ା ପନ୍ଦର ହଜାର ଆରୁପିସ୍ ଟୁ ଜିରୋ ଶୂନ୍ୟ ଶୂନ୍ୟ ଶୂନ୍ୟ ଆଟେ | [141706-api-147.wav](../../out/findings/F60/clips/141706-api-147.wav) |
| N-17 | en-IN | Rates rose 5-10% now. | none | Rates rose five to ten percent now. | [142514-api-37.wav](../../out/findings/F60/clips/142514-api-37.wav) |
| N-17 | en-IN | Rates rose 5%–10% now. | none | Rates rose five percent ten percent now | [142514-api-38.wav](../../out/findings/F60/clips/142514-api-38.wav) |
| N-17 | en-IN | Rates rose 5% - 10% now. | none | Rates rose five percent ten percent now | [142514-api-39.wav](../../out/findings/F60/clips/142514-api-39.wav) |
| N-17 | en-IN | Pay is ₹10k-15k now. | none | Pay is ten thousand R U P E E E S one five K now | [142514-api-40.wav](../../out/findings/F60/clips/142514-api-40.wav) |
| N-17 | en-IN | Pay is ₹10 lakh-12 lakh. | none | Pay is ten lakh R U P E S one two lakh | [142514-api-41.wav](../../out/findings/F60/clips/142514-api-41.wav) |
| N-17 | en-IN | Rates rose 5% to 10% now. | none | Rates rose five percent to ten percent now | [142514-api-42.wav](../../out/findings/F60/clips/142514-api-42.wav) |

## F61. A vaccine range 2°C-8°C spells out C E L S I U S and the 8 is unclear

**Severity: Critical.** 'Store the vaccine at 2°C-8°C' is said as 'two degree C E L S I U S H C'. In some clips the 8 is heard as 'eight C', in others as H, A or not at all. '180°C-200°C' is 'one hundred and eighty degree C E L S I U S two zero zero'. All 11 languages, two voices in each. '2°C to 8°C' is right; with a long dash both numbers are said but the 'to' is lost.

Source runs: `skill-1798534026019-1` (2026-12-29-141706-api-live), `skill-1798534514533-1` (2026-12-29-142514-api-live). Every request and reply: [F61/evidence.json](F61/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-25 | en-IN | Store the vaccine at 2°C-8°C. | none | Store the vaccine at two degree C E L L S I U S | [141706-api-94.wav](../../out/findings/F61/clips/141706-api-94.wav) |
| N-25 | en-IN | Humidity must be 40%-60%. | none | Humility must be forty percent minus sixty percent | [141706-api-95.wav](../../out/findings/F61/clips/141706-api-95.wav) |
| N-25 | en-IN | Store at 20°C - 25°C only. | none | Store at twenty degree celsius twenty five degree celsius only | [141706-api-96.wav](../../out/findings/F61/clips/141706-api-96.wav) |
| N-25 | en-IN | Store the vaccine at 2°C-8°C. | none | Store the vaccine at two degree C. E L S I U S H C. | [141706-api-97.wav](../../out/findings/F61/clips/141706-api-97.wav) |
| N-25 | en-IN | Humidity must be 40%-60%. | none | Triminity must be forty percent minus sixty percent | [141706-api-98.wav](../../out/findings/F61/clips/141706-api-98.wav) |
| N-25 | en-IN | Store at 20°C - 25°C only. | none | Store at twenty degrees Celsius twenty five degrees Celsius only | [141706-api-99.wav](../../out/findings/F61/clips/141706-api-99.wav) |
| N-26 | hi-IN | टीका 2°C-8°C पर रखें। | none | टीका दो डिग्री सी ई एल एस आई यू एस ए सी पर रखें। | [141706-api-100.wav](../../out/findings/F61/clips/141706-api-100.wav) |
| N-26 | hi-IN | छूट 5%-10% है। | none | छोटा पाँच परसेंट माइनस दस परसेंट है। | [141706-api-101.wav](../../out/findings/F61/clips/141706-api-101.wav) |
| N-27 | ta-IN | தடுப்பூசியை 2°C-8°C இல் வைக்கவும். | none | தடுப்பூசியை இரண்டு டிகிரி சி இ எல் எஸ் எயிட் சி இல் வைக்கவும் | [141706-api-102.wav](../../out/findings/F61/clips/141706-api-102.wav) |
| N-27 | ta-IN | தள்ளுபடி 5%-10% ஆகும். | none | தள்ளுபடி ஐந்து பர்சென்ட் மைனஸ் பத்து பர்சென்ட் ஆகும் | [141706-api-103.wav](../../out/findings/F61/clips/141706-api-103.wav) |
| N-28 | te-IN | టీకాను 2°C-8°C వద్ద ఉంచండి. | none | టీకాను రెండు డిగ్రీ సీ ఈ ఎల్ ఎల్ ఎస్ ఐ యూ ఎస్ ఎయిట్ సీ వద్ద ఉంచండి | [141706-api-104.wav](../../out/findings/F61/clips/141706-api-104.wav) |
| N-28 | te-IN | తగ్గింపు 5%-10% ఉంది. | none | తగ్గింపు ఐదు పర్సెంట్ మైనస్ పది పర్సెంట్ ఉంది | [141706-api-105.wav](../../out/findings/F61/clips/141706-api-105.wav) |
| N-29 | bn-IN | টিকা 2°C-8°C এ রাখুন। | none | টিকা দুই ডিগ্রি সি ই এলস ই ইউ এইচ সি এ রাখুন। | [141706-api-106.wav](../../out/findings/F61/clips/141706-api-106.wav) |
| N-29 | bn-IN | ছাড় 5%-10% আছে। | none | ছাড় পাঁচ পার্সেন্ট মাইনাস দশ পার্সেন্ট আছে | [141706-api-107.wav](../../out/findings/F61/clips/141706-api-107.wav) |
| N-30 | mr-IN | लस 2°C-8°C वर ठेवा. | none | लस दोन डिग्री सी एल्स आय यू एस एट सी वर ठेवा | [141706-api-108.wav](../../out/findings/F61/clips/141706-api-108.wav) |
| N-30 | mr-IN | सूट 5%-10% आहे. | none | सूट पाच पर्सेंट मायनस दहा पर्सेंट आहे | [141706-api-109.wav](../../out/findings/F61/clips/141706-api-109.wav) |
| N-31 | kn-IN | ಲಸಿಕೆಯನ್ನು 2°C-8°C ನಲ್ಲಿ ಇಡಿ. | none | ಲಸಿಕೆಯನ್ನು ಎರಡು ಡಿಗ್ರಿ ಸಿ ಎಲ್ ಎಸ್ ಯು ಎಸ್ ಎಚ್ ಇ ನಲ್ಲಿ ಇಡಿ | [141706-api-110.wav](../../out/findings/F61/clips/141706-api-110.wav) |
| N-31 | kn-IN | ರಿಯಾಯಿತಿ 5%-10% ಇದೆ. | none | ರಿಯಾಯಿತಿ ಐದು ಪರ್ಸೆಂಟ್ ಮೈನಸ್ ಹತ್ತು ಪರ್ಸೆಂಟ್ ಇದೆ | [141706-api-111.wav](../../out/findings/F61/clips/141706-api-111.wav) |
| N-1 | hi-IN | इंसुलिन 2°C-8°C पर रखें। | none | इंसुलिन दो डिग्री सी ई ई एल एल एस आई यू एस एट सी पर रखें। | [142514-api-1.wav](../../out/findings/F61/clips/142514-api-1.wav) |
| N-1 | hi-IN | इंसुलिन 2°C-8°C पर रखें। | none | इंसुलिन दो डिग्री सी ई ई एल एस आई यू एस एट सी पर रखें। | [142514-api-2.wav](../../out/findings/F61/clips/142514-api-2.wav) |
| N-2 | ta-IN | இன்சுலினை 2°C-8°C இல் வைக்கவும். | none | இன்சுலினை இரண்டு டிகிரி சி எல் சி யு எஸ் எயிட் சி இல் வைக்கவும் | [142514-api-3.wav](../../out/findings/F61/clips/142514-api-3.wav) |
| N-2 | ta-IN | இன்சுலினை 2°C-8°C இல் வைக்கவும். | none | இன்சுலினை இரண்டு டிகிரி சி எல் எல் சி யு எஸ் எச் சி யில் வைக்கவும் | [142514-api-4.wav](../../out/findings/F61/clips/142514-api-4.wav) |
| N-3 | te-IN | ఇన్సులిన్ 2°C-8°C వద్ద ఉంచండి. | none | ఇన్సులిన్ రెండు డిగ్రీ సీ ఈ ఎల్ ఎస్ ఐ యూ ఎస్ ఎయిట్ సీ వద్ద ఉంచండి | [142514-api-5.wav](../../out/findings/F61/clips/142514-api-5.wav) |
| N-3 | te-IN | ఇన్సులిన్ 2°C-8°C వద్ద ఉంచండి. | none | ఇన్సులిన్ రెండు డిగ్రీ సీ ఈ ఈ ఎల్ ఎస్ ఐ యూ ఎస్ హెచ్ సి వద్ద ఉంచండి | [142514-api-6.wav](../../out/findings/F61/clips/142514-api-6.wav) |
| N-4 | bn-IN | ইনসুলিন 2°C-8°C এ রাখুন। | none | ইনসুলিন দুই ডিগ্রি সি ই এলস আই ইউ এস এইচ সি এ রাখুন। | [142514-api-7.wav](../../out/findings/F61/clips/142514-api-7.wav) |
| N-4 | bn-IN | ইনসুলিন 2°C-8°C এ রাখুন। | none | ইনসুলিন দুই ডিগ্রি সি ই এল এস আই ইউ এস ই এ এসে রাখুন। | [142514-api-8.wav](../../out/findings/F61/clips/142514-api-8.wav) |
| N-5 | mr-IN | इन्सुलिन 2°C-8°C वर ठेवा. | none | इन्सुलिन दोन डिग्री सी ई एल एस आय यू एस एट सीवर ठेवा | [142514-api-9.wav](../../out/findings/F61/clips/142514-api-9.wav) |
| N-5 | mr-IN | इन्सुलिन 2°C-8°C वर ठेवा. | none | इन्सुलिन दोन डिग्री सी एल एस आय यू एस एट सी वर ठेवा | [142514-api-10.wav](../../out/findings/F61/clips/142514-api-10.wav) |
| N-6 | kn-IN | ಇನ್ಸುಲಿನ್ 2°C-8°C ನಲ್ಲಿ ಇಡಿ. | none | ಇನ್ಸುಲಿನ್ ಎರಡು ಡಿಗ್ರಿ ಸಿ ಇ ಎಲ್ ಎಸ್ ಐ ಇ ಯು ಎಸ್ ಎ ಟಿ ಸಿ ನಲ್ಲಿ ಇಡಿ | [142514-api-11.wav](../../out/findings/F61/clips/142514-api-11.wav) |
| N-6 | kn-IN | ಇನ್ಸುಲಿನ್ 2°C-8°C ನಲ್ಲಿ ಇಡಿ. | none | ಇನ್ಸುಲಿನ್ ಎರಡು ಡಿಗ್ರಿ ಸಿ ಇ ಎಲ್ ಎಸ್ ಐ ಯು ಎಸ್ ಏಟ್ ಸಿ ನಲ್ಲಿ ಇಡಿ | [142514-api-12.wav](../../out/findings/F61/clips/142514-api-12.wav) |
| N-7 | gu-IN | ઇન્સ્યુલિન 2°C-8°C પર રાખો. | none | ઇન્સ્યુલિન બે ડિગ્રી સી ઈ એલ આઈ યુ એસ એટ સી પર રાખો | [142514-api-13.wav](../../out/findings/F61/clips/142514-api-13.wav) |
| N-7 | gu-IN | ઇન્સ્યુલિન 2°C-8°C પર રાખો. | none | ઇન્સ્યુલિન બે ડિગ્રી સી ઈ એલ એસ આઈ યુ એસ એટ સી પર રાખો | [142514-api-14.wav](../../out/findings/F61/clips/142514-api-14.wav) |
| N-8 | pa-IN | ਇਨਸੁਲਿਨ 2°C-8°C ਤੇ ਰੱਖੋ। | none | ਇਨਸੁਲਿਨ ਦੋ ਡਿਗਰੀ ਸੀ ਈ ਐਲ ਐਸ ਆਈ ਯੂ ਐਸ ਏਟ ਸੀ ਤੇ ਰੱਖੋ। | [142514-api-15.wav](../../out/findings/F61/clips/142514-api-15.wav) |
| N-8 | pa-IN | ਇਨਸੁਲਿਨ 2°C-8°C ਤੇ ਰੱਖੋ। | none | ਇਨਸੁਲਿਨ ਦੋ ਡਿਗਰੀ ਸੀ ਈ ਐਲ ਐਸ ਆਈ ਯੂ ਐਸ ਏਟ ਸੀ ਤੇ ਰੱਖੋ। | [142514-api-16.wav](../../out/findings/F61/clips/142514-api-16.wav) |
| N-9 | ml-IN | ഇൻസുലിൻ 2°C-8°C ൽ സൂക്ഷിക്കുക. | none | ഇൻസുലിൻ രണ്ട് ഡിഗ്രി സി ഇ എൽ എൽ എസ് ഐ യു എസ് എയ്റ്റ് സി യിൽ സൂക്ഷിക്കുക | [142514-api-17.wav](../../out/findings/F61/clips/142514-api-17.wav) |
| N-9 | ml-IN | ഇൻസുലിൻ 2°C-8°C ൽ സൂക്ഷിക്കുക. | none | ഇൻസുലിൻ രണ്ട് ഡിഗ്രി സി ഇ എൽ എസ് ഐ യു എസ് എയിറ്റ് സി യിൽ സൂക്ഷിക്കുക | [142514-api-18.wav](../../out/findings/F61/clips/142514-api-18.wav) |
| N-10 | od-IN | ଇନସୁଲିନ୍ 2°C-8°C ରେ ରଖନ୍ତୁ। | none | ଇନ୍ସୁଲିନ୍ ଦୁଇ ଡିଗ୍ରୀ ସି ଇ ଏଲ୍ ଏସ୍ ଆଇ ୟୁ ଏସ୍ ଏଇଟ୍ ସି ରେ ରଖନ୍ତୁ। | [142514-api-19.wav](../../out/findings/F61/clips/142514-api-19.wav) |
| N-10 | od-IN | ଇନସୁଲିନ୍ 2°C-8°C ରେ ରଖନ୍ତୁ। | none | ଇନ୍ସୁଲିନ୍ ଦୁଇ ଡିଗ୍ରୀ ସି ଇ ଏଲ୍ ଏସ୍ ଆଇ ୟୁ ଏସ୍ ଏଇଟ୍ ସି ରେ ରଖନ୍ତୁ। | [142514-api-20.wav](../../out/findings/F61/clips/142514-api-20.wav) |
| N-11 | en-IN | Keep insulin at 2°C-8°C. | none | Keep insulin at two degree C E L L S I U S eight C | [142514-api-21.wav](../../out/findings/F61/clips/142514-api-21.wav) |
| N-11 | en-IN | Keep insulin at 2-8°C. | none | Keep insulin at two eight C | [142514-api-22.wav](../../out/findings/F61/clips/142514-api-22.wav) |
| N-11 | en-IN | Keep insulin at 2°C–8°C. | none | Keep insulin at two degrees Celsius eight degrees Celsius | [142514-api-23.wav](../../out/findings/F61/clips/142514-api-23.wav) |
| N-11 | en-IN | Keep insulin at 2°C-8°C. | none | Keep insulin at two degree C E L S I U A C | [142514-api-24.wav](../../out/findings/F61/clips/142514-api-24.wav) |
| N-11 | en-IN | Keep insulin at 2-8°C. | none | Keep insulin at two eight C | [142514-api-25.wav](../../out/findings/F61/clips/142514-api-25.wav) |
| N-11 | en-IN | Keep insulin at 2°C–8°C. | none | Keep insulin at two degree celsius eight degree celsius | [142514-api-26.wav](../../out/findings/F61/clips/142514-api-26.wav) |
| N-12 | en-IN | Freeze it at -20°C. | none | Chill it at minus twenty degrees Celsius. | [142514-api-27.wav](../../out/findings/F61/clips/142514-api-27.wav) |
| N-12 | en-IN | Freeze it at -25°C to -15°C. | none | Freeze it at minus twenty five degrees Celsius to minus fifteen degrees Celsius. | [142514-api-28.wav](../../out/findings/F61/clips/142514-api-28.wav) |
| N-12 | en-IN | Body heat is 36.5°C-37.5°C. | none | Body heat is thirty six point five degrees C E L S I U three seven five degrees Celsius | [142514-api-29.wav](../../out/findings/F61/clips/142514-api-29.wav) |
| N-12 | en-IN | Bake at 180°C-200°C. | none | Bake at one hundred and eighty degree C E L S I U S two zero zero | [142514-api-30.wav](../../out/findings/F61/clips/142514-api-30.wav) |
| N-12 | en-IN | Warm it to 98°F-100°F. | none | Warm it to ninety eight degree F A H R E N H E I T one zero zero F | [142514-api-31.wav](../../out/findings/F61/clips/142514-api-31.wav) |
| N-12 | en-IN | Keep insulin at 2°C to 8°C. | none | Keep insulin at two degree Celsius to eight degree Celsius. | [142514-api-32.wav](../../out/findings/F61/clips/142514-api-32.wav) |

## F62. A percent range is said with minus: 40%-60% is forty percent minus sixty percent

**Severity: High.** 'Humidity must be 40%-60%' and '5%-10%' are said with 'minus' in all 11 languages (English with two voices, the others with one). '5-10%' and '5% to 10%' are right.

Source runs: `skill-1798533416438-1` (2026-12-29-140656-api-live), `skill-1798534026019-1` (2026-12-29-141706-api-live), `skill-1798534514533-1` (2026-12-29-142514-api-live). Every request and reply: [F62/evidence.json](F62/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-9 | en-IN | Rates rose 5%-10% now. | none | Rates rose five percent minus ten percent now | [140656-api-68.wav](../../out/findings/F62/clips/140656-api-68.wav) |
| N-9 | en-IN | Lose 5-10 kg slowly. | none | Lose five one zero kg slowly | [140656-api-69.wav](../../out/findings/F62/clips/140656-api-69.wav) |
| N-9 | en-IN | For ages 5-10 years. | none | For ages five tablespoons one zero years. | [140656-api-70.wav](../../out/findings/F62/clips/140656-api-70.wav) |
| N-9 | en-IN | Wait 10-15 min here. | none | Wheat one zero one five min here | [140656-api-71.wav](../../out/findings/F62/clips/140656-api-71.wav) |
| N-9 | en-IN | Boil for 5-7 minutes. | none | Boil for five seven minutes | [140656-api-72.wav](../../out/findings/F62/clips/140656-api-72.wav) |
| N-9 | en-IN | Walk 2-3 km daily. | none | Walk two three k m daily | [140656-api-73.wav](../../out/findings/F62/clips/140656-api-73.wav) |
| N-25 | en-IN | Store the vaccine at 2°C-8°C. | none | Store the vaccine at two degree C E L L S I U S | [141706-api-94.wav](../../out/findings/F62/clips/141706-api-94.wav) |
| N-25 | en-IN | Humidity must be 40%-60%. | none | Humility must be forty percent minus sixty percent | [141706-api-95.wav](../../out/findings/F62/clips/141706-api-95.wav) |
| N-25 | en-IN | Store at 20°C - 25°C only. | none | Store at twenty degree celsius twenty five degree celsius only | [141706-api-96.wav](../../out/findings/F62/clips/141706-api-96.wav) |
| N-25 | en-IN | Store the vaccine at 2°C-8°C. | none | Store the vaccine at two degree C. E L S I U S H C. | [141706-api-97.wav](../../out/findings/F62/clips/141706-api-97.wav) |
| N-25 | en-IN | Humidity must be 40%-60%. | none | Triminity must be forty percent minus sixty percent | [141706-api-98.wav](../../out/findings/F62/clips/141706-api-98.wav) |
| N-25 | en-IN | Store at 20°C - 25°C only. | none | Store at twenty degrees Celsius twenty five degrees Celsius only | [141706-api-99.wav](../../out/findings/F62/clips/141706-api-99.wav) |
| N-26 | hi-IN | टीका 2°C-8°C पर रखें। | none | टीका दो डिग्री सी ई एल एस आई यू एस ए सी पर रखें। | [141706-api-100.wav](../../out/findings/F62/clips/141706-api-100.wav) |
| N-26 | hi-IN | छूट 5%-10% है। | none | छोटा पाँच परसेंट माइनस दस परसेंट है। | [141706-api-101.wav](../../out/findings/F62/clips/141706-api-101.wav) |
| N-27 | ta-IN | தடுப்பூசியை 2°C-8°C இல் வைக்கவும். | none | தடுப்பூசியை இரண்டு டிகிரி சி இ எல் எஸ் எயிட் சி இல் வைக்கவும் | [141706-api-102.wav](../../out/findings/F62/clips/141706-api-102.wav) |
| N-27 | ta-IN | தள்ளுபடி 5%-10% ஆகும். | none | தள்ளுபடி ஐந்து பர்சென்ட் மைனஸ் பத்து பர்சென்ட் ஆகும் | [141706-api-103.wav](../../out/findings/F62/clips/141706-api-103.wav) |
| N-28 | te-IN | టీకాను 2°C-8°C వద్ద ఉంచండి. | none | టీకాను రెండు డిగ్రీ సీ ఈ ఎల్ ఎల్ ఎస్ ఐ యూ ఎస్ ఎయిట్ సీ వద్ద ఉంచండి | [141706-api-104.wav](../../out/findings/F62/clips/141706-api-104.wav) |
| N-28 | te-IN | తగ్గింపు 5%-10% ఉంది. | none | తగ్గింపు ఐదు పర్సెంట్ మైనస్ పది పర్సెంట్ ఉంది | [141706-api-105.wav](../../out/findings/F62/clips/141706-api-105.wav) |
| N-29 | bn-IN | টিকা 2°C-8°C এ রাখুন। | none | টিকা দুই ডিগ্রি সি ই এলস ই ইউ এইচ সি এ রাখুন। | [141706-api-106.wav](../../out/findings/F62/clips/141706-api-106.wav) |
| N-29 | bn-IN | ছাড় 5%-10% আছে। | none | ছাড় পাঁচ পার্সেন্ট মাইনাস দশ পার্সেন্ট আছে | [141706-api-107.wav](../../out/findings/F62/clips/141706-api-107.wav) |
| N-30 | mr-IN | लस 2°C-8°C वर ठेवा. | none | लस दोन डिग्री सी एल्स आय यू एस एट सी वर ठेवा | [141706-api-108.wav](../../out/findings/F62/clips/141706-api-108.wav) |
| N-30 | mr-IN | सूट 5%-10% आहे. | none | सूट पाच पर्सेंट मायनस दहा पर्सेंट आहे | [141706-api-109.wav](../../out/findings/F62/clips/141706-api-109.wav) |
| N-31 | kn-IN | ಲಸಿಕೆಯನ್ನು 2°C-8°C ನಲ್ಲಿ ಇಡಿ. | none | ಲಸಿಕೆಯನ್ನು ಎರಡು ಡಿಗ್ರಿ ಸಿ ಎಲ್ ಎಸ್ ಯು ಎಸ್ ಎಚ್ ಇ ನಲ್ಲಿ ಇಡಿ | [141706-api-110.wav](../../out/findings/F62/clips/141706-api-110.wav) |
| N-31 | kn-IN | ರಿಯಾಯಿತಿ 5%-10% ಇದೆ. | none | ರಿಯಾಯಿತಿ ಐದು ಪರ್ಸೆಂಟ್ ಮೈನಸ್ ಹತ್ತು ಪರ್ಸೆಂಟ್ ಇದೆ | [141706-api-111.wav](../../out/findings/F62/clips/141706-api-111.wav) |
| N-13 | gu-IN | છૂટ 5%-10% છે. | none | છૂટ પાંચ પર્સેન્ટ માઇનસ દસ પર્સેન્ટ છે | [142514-api-33.wav](../../out/findings/F62/clips/142514-api-33.wav) |
| N-14 | pa-IN | ਛੋਟ 5%-10% ਹੈ। | none | ਛੋਟ ਪੰਜ ਪਰਸੈਂਟ ਮਾਈਨਸ ਦਸ ਪਰਸੈਂਟ ਹੈ। | [142514-api-34.wav](../../out/findings/F62/clips/142514-api-34.wav) |
| N-15 | ml-IN | കിഴിവ് 5%-10% ആണ്. | none | കിഴിവ് അഞ്ച് പെർസെന്റ് മൈനസ് പത്ത് പെർസെന്റാണ് | [142514-api-35.wav](../../out/findings/F62/clips/142514-api-35.wav) |
| N-16 | od-IN | ରିହାତି 5%-10% ଅଛି। | none | ରିହାତି ପାଞ୍ଚ ପର୍ସେଣ୍ଟ ମାଇନସ୍ ଦଶ ପର୍ସେଣ୍ଟ ଅଛି | [142514-api-36.wav](../../out/findings/F62/clips/142514-api-36.wav) |
| N-17 | en-IN | Rates rose 5-10% now. | none | Rates rose five to ten percent now. | [142514-api-37.wav](../../out/findings/F62/clips/142514-api-37.wav) |
| N-17 | en-IN | Rates rose 5%–10% now. | none | Rates rose five percent ten percent now | [142514-api-38.wav](../../out/findings/F62/clips/142514-api-38.wav) |
| N-17 | en-IN | Rates rose 5% - 10% now. | none | Rates rose five percent ten percent now | [142514-api-39.wav](../../out/findings/F62/clips/142514-api-39.wav) |
| N-17 | en-IN | Pay is ₹10k-15k now. | none | Pay is ten thousand R U P E E E S one five K now | [142514-api-40.wav](../../out/findings/F62/clips/142514-api-40.wav) |
| N-17 | en-IN | Pay is ₹10 lakh-12 lakh. | none | Pay is ten lakh R U P E S one two lakh | [142514-api-41.wav](../../out/findings/F62/clips/142514-api-41.wav) |
| N-17 | en-IN | Rates rose 5% to 10% now. | none | Rates rose five percent to ten percent now | [142514-api-42.wav](../../out/findings/F62/clips/142514-api-42.wav) |

## F63. Initials after a number are said as units: 2021 CM Stalin is centimeter Stalin

**Severity: High.** 'In 2021 CM Stalin took office' is said as 'Centimeter Stalin', 'In 2007 KG Balakrishnan' as 'kilogram Balakrishnan', 'In 2019 ML Khattar' as 'Milliliter Khattar', '3 HR managers' as 'three hour managers', '5 HP laptops' as 'horsepower', 'MM Naravane' as 'millimeter', '10 ML models' as 'ten milliliter models'. CM or HR also in hi, ta, te, bn, mr, kn, gu. Two voices. TB, KL, MS, PM, GB, DB, CC, AC and PV are right. Extends F4.

Source runs: `skill-1798533416438-1` (2026-12-29-140656-api-live), `skill-1798534026019-1` (2026-12-29-141706-api-live), `skill-1798534514533-1` (2026-12-29-142514-api-live). Every request and reply: [F63/evidence.json](F63/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-1 | en-IN | In 2021 CM Stalin took office. | none | In two thousand and twenty one, Centimeter Stalin took office. | [140656-api-1.wav](../../out/findings/F63/clips/140656-api-1.wav) |
| N-1 | en-IN | In 2020 MS Dhoni retired. | none | In twenty twenty, M S Dhoni retired. | [140656-api-2.wav](../../out/findings/F63/clips/140656-api-2.wav) |
| N-1 | en-IN | In 2019 KG classes were closed. | none | In two thousand and nineteen, kilogram classes were closed. | [140656-api-3.wav](../../out/findings/F63/clips/140656-api-3.wav) |
| N-1 | en-IN | In 2021 CM Stalin took office. | none | In two thousand and twenty one, Centimeter Stalin took office. | [140656-api-4.wav](../../out/findings/F63/clips/140656-api-4.wav) |
| N-1 | en-IN | In 2020 MS Dhoni retired. | none | In twenty twenty, M S Dhoni retired. | [140656-api-5.wav](../../out/findings/F63/clips/140656-api-5.wav) |
| N-1 | en-IN | In 2019 KG classes were closed. | none | In two thousand and nineteen kilogram classes were closed. | [140656-api-6.wav](../../out/findings/F63/clips/140656-api-6.wav) |
| N-2 | en-IN | We tested 10 ML models here. | none | We tested ten milliliter models here. | [140656-api-7.wav](../../out/findings/F63/clips/140656-api-7.wav) |
| N-2 | en-IN | Buy 5 GM cars now. | none | Buy five gram cars now. | [140656-api-8.wav](../../out/findings/F63/clips/140656-api-8.wav) |
| N-2 | en-IN | Shop 12 MG Road is shut. | none | Shop twelve milligram road is shut. | [140656-api-9.wav](../../out/findings/F63/clips/140656-api-9.wav) |
| N-2 | en-IN | In 1949 KM Cariappa led the army. | none | In one thousand nine hundred and forty nine kilometer, Karyappa led the army. | [140656-api-10.wav](../../out/findings/F63/clips/140656-api-10.wav) |
| N-2 | en-IN | In 2014 PM Modi won. | none | In twenty fourteen P M Modi won | [140656-api-11.wav](../../out/findings/F63/clips/140656-api-11.wav) |
| N-2 | en-IN | At 10 AM CM Stalin spoke. | none | At ten a m c m stalin spoke | [140656-api-12.wav](../../out/findings/F63/clips/140656-api-12.wav) |
| N-4 | hi-IN | 2021 में CM योगी आए। | none | दो हज़ार इक्कीस में सी एम योगी आए। | [140656-api-20.wav](../../out/findings/F63/clips/140656-api-20.wav) |
| N-4 | hi-IN | साल 2021 CM योगी जीते। | none | साल दो हज़ार इक्कीस सेंटीमीटर योगी जीते। | [140656-api-21.wav](../../out/findings/F63/clips/140656-api-21.wav) |
| N-4 | hi-IN | दुकान 12 MG रोड पर है। | none | दुकान बारह मिलीग्राम रोड पर है। | [140656-api-22.wav](../../out/findings/F63/clips/140656-api-22.wav) |
| N-4 | hi-IN | साल 2020 MS धोनी हटे। | none | साल दो हज़ार बीस एम एस धोनी हटे। | [140656-api-23.wav](../../out/findings/F63/clips/140656-api-23.wav) |
| N-4 | hi-IN | साल 2021 मुख्यमंत्री योगी जीते। | none | साल दो हज़ार इक्कीस मुख्यमंत्री योगी जीते। | [140656-api-24.wav](../../out/findings/F63/clips/140656-api-24.wav) |
| N-5 | ta-IN | கடந்த 2021 CM ஸ்டாலின் வென்றார். | none | கடந்த இரண்டாயிரத்து இருபத்து ஒன்று சென்டிமீட்டர் ஸ்டாலின் வென்றார் | [140656-api-30.wav](../../out/findings/F63/clips/140656-api-30.wav) |
| N-5 | ta-IN | கடை 12 MG ரோட்டில் உள்ளது. | none | கடை பன்னிரெண்டு மில்லிகிராம் ரோட்டில் உள்ளது | [140656-api-31.wav](../../out/findings/F63/clips/140656-api-31.wav) |
| N-5 | ta-IN | கடந்த 2020 MS தோனி விலகினார். | none | கடந்த இரண்டு பூஜ்ஜியம் இரண்டு பூஜ்ஜியம் எம் எஸ் தோனி விலகினார் | [140656-api-32.wav](../../out/findings/F63/clips/140656-api-32.wav) |
| N-5 | ta-IN | கடந்த 2021 முதல்வர் ஸ்டாலின் வென்றார். | none | கடந்த இரண்டு பூஜ்ஜியம் இரண்டு ஒன்று முதல்வர் ஸ்டாலின் வென்றார் | [140656-api-33.wav](../../out/findings/F63/clips/140656-api-33.wav) |
| N-1 | en-IN | We treated 5 TB patients. | none | We treated five TB patients. | [141706-api-1.wav](../../out/findings/F63/clips/141706-api-1.wav) |
| N-1 | en-IN | Hire 3 HR managers now. | none | Hire three hour managers now. | [141706-api-2.wav](../../out/findings/F63/clips/141706-api-2.wav) |
| N-1 | en-IN | In 2023 TB killed many. | none | In two thousand and twenty three, T B killed many | [141706-api-3.wav](../../out/findings/F63/clips/141706-api-3.wav) |
| N-1 | en-IN | We treated 5 TB patients. | none | We treated five TB patients. | [141706-api-4.wav](../../out/findings/F63/clips/141706-api-4.wav) |
| N-1 | en-IN | Hire 3 HR managers now. | none | Hire three R managers now. | [141706-api-5.wav](../../out/findings/F63/clips/141706-api-5.wav) |
| N-1 | en-IN | In 2023 TB killed many. | none | In two thousand and twenty three, T B killed many. | [141706-api-6.wav](../../out/findings/F63/clips/141706-api-6.wav) |
| N-2 | en-IN | Buy 5 HP laptops now. | none | Buy five horsepower laptops now. | [141706-api-13.wav](../../out/findings/F63/clips/141706-api-13.wav) |
| N-2 | en-IN | In 2019 MM Naravane led us. | none | In two thousand and nineteen millimeter Naravane led us | [141706-api-14.wav](../../out/findings/F63/clips/141706-api-14.wav) |
| N-2 | en-IN | Shop 7 GB Road is shut. | none | Shop seven G B Road is shut | [141706-api-15.wav](../../out/findings/F63/clips/141706-api-15.wav) |
| N-2 | en-IN | Read the 5 SEC rules. | none | Read the five second rules. | [141706-api-16.wav](../../out/findings/F63/clips/141706-api-16.wav) |
| N-2 | en-IN | Two of the 5 PA jobs left. | none | Two of the five Pascal jobs left. | [141706-api-17.wav](../../out/findings/F63/clips/141706-api-17.wav) |
| N-2 | en-IN | He ran 3 DB servers. | none | He ran three DB servers. | [141706-api-18.wav](../../out/findings/F63/clips/141706-api-18.wav) |
| N-18 | en-IN | In 2023 KL Rahul hit a hundred. | none | In twenty twenty three K L Rahul hit a hundred | [142514-api-43.wav](../../out/findings/F63/clips/142514-api-43.wav) |
| N-18 | en-IN | In 2007 KG Balakrishnan took the oath. | none | In two thousand and seven kilogram Balakrishnan took the oath | [142514-api-44.wav](../../out/findings/F63/clips/142514-api-44.wav) |
| N-18 | en-IN | In 2019 ML Khattar won again. | none | In two thousand and nineteen, Milliliter Khattar won again. | [142514-api-45.wav](../../out/findings/F63/clips/142514-api-45.wav) |
| N-18 | en-IN | In 2023 KL Rahul hit a hundred. | none | In twenty twenty three, K L Rahul hit a hundred. | [142514-api-46.wav](../../out/findings/F63/clips/142514-api-46.wav) |
| N-18 | en-IN | In 2007 KG Balakrishnan took the oath. | none | In two thousand and seven, kilogram Balakrishnan took the oath. | [142514-api-47.wav](../../out/findings/F63/clips/142514-api-47.wav) |
| N-18 | en-IN | In 2019 ML Khattar won again. | none | In two thousand and nineteen, Milliliter Khattar won again. | [142514-api-48.wav](../../out/findings/F63/clips/142514-api-48.wav) |
| N-19 | en-IN | We fixed 5 CC cameras here. | none | We fixed five c c cameras here. | [142514-api-55.wav](../../out/findings/F63/clips/142514-api-55.wav) |
| N-19 | en-IN | Book 5 AC rooms now. | none | Book five a c rooms now | [142514-api-56.wav](../../out/findings/F63/clips/142514-api-56.wav) |
| N-19 | en-IN | In 2024 HR called me. | none | In two thousand twenty four our called me | [142514-api-57.wav](../../out/findings/F63/clips/142514-api-57.wav) |
| N-19 | en-IN | In 2019 GM crops were banned. | none | In two thousand and nineteen, gram crops were banned. | [142514-api-58.wav](../../out/findings/F63/clips/142514-api-58.wav) |
| N-19 | en-IN | In 2016 PV Sindhu won. | none | In twenty sixteen P. V. Sindhu won | [142514-api-59.wav](../../out/findings/F63/clips/142514-api-59.wav) |
| N-19 | en-IN | The 2 MT exams are over. | none | The two empty exams are over. | [142514-api-60.wav](../../out/findings/F63/clips/142514-api-60.wav) |
| N-21 | hi-IN | साल 2023 KL राहुल खेले। | none | साल दो हज़ार तेईस के एल राहुल खेले। | [142514-api-62.wav](../../out/findings/F63/clips/142514-api-62.wav) |
| N-21 | hi-IN | हमें 3 HR मैनेजर चाहिए। | none | हमें तीन आर मैनेजर चाहिए। | [142514-api-63.wav](../../out/findings/F63/clips/142514-api-63.wav) |
| N-21 | hi-IN | साल 2023 KL राहुल खेले। | none | साल दो हज़ार तेईस के एल राहुल खेले। | [142514-api-64.wav](../../out/findings/F63/clips/142514-api-64.wav) |
| N-21 | hi-IN | हमें 3 HR मैनेजर चाहिए। | none | हमें तीन आवर मैनेजर चाहिए। | [142514-api-65.wav](../../out/findings/F63/clips/142514-api-65.wav) |
| N-22 | ta-IN | கடந்த 2023 KL ராகுல் ஆடினார். | none | கடந்த இரண்டு பூஜ்ஜியம் இரண்டு மூன்று கே எல் ராகுல் ஆடினார் | [142514-api-66.wav](../../out/findings/F63/clips/142514-api-66.wav) |
| N-22 | ta-IN | எங்களுக்கு 3 HR மேலாளர்கள் வேண்டும். | none | எங்களுக்கு மூன்று அவர் மேலாளர்கள் வேண்டும் | [142514-api-67.wav](../../out/findings/F63/clips/142514-api-67.wav) |
| N-22 | ta-IN | கடந்த 2023 KL ராகுல் ஆடினார். | none | கடந்த இரண்டு பூஜ்ஜியம் இரண்டு மூன்று கே எல் ராகுல் ஆடினார் | [142514-api-68.wav](../../out/findings/F63/clips/142514-api-68.wav) |
| N-22 | ta-IN | எங்களுக்கு 3 HR மேலாளர்கள் வேண்டும். | none | எங்களுக்கு மூன்று அவர் மேலாளர்கள் வேண்டும் | [142514-api-69.wav](../../out/findings/F63/clips/142514-api-69.wav) |
| N-23 | te-IN | గత 2023 CM రేవంత్ గెలిచారు. | none | గత రెండు వేల ఇరవై మూడు సెంటీమీటర్ రేవంత్ గెలిచారు | [142514-api-70.wav](../../out/findings/F63/clips/142514-api-70.wav) |
| N-23 | te-IN | మాకు 3 HR మేనేజర్లు కావాలి. | none | మాకు మూడు ఓవర్ మేనేజర్లు కావాలి | [142514-api-71.wav](../../out/findings/F63/clips/142514-api-71.wav) |
| N-23 | te-IN | గత 2023 CM రేవంత్ గెలిచారు. | none | గత రెండు వేల ఇరవై మూడు సెంటీమీటర్ రేవంత్ గెలిచారు | [142514-api-72.wav](../../out/findings/F63/clips/142514-api-72.wav) |
| N-23 | te-IN | మాకు 3 HR మేనేజర్లు కావాలి. | none | మాకు మూడు అవర్ మేనేజర్లు కావాలి | [142514-api-73.wav](../../out/findings/F63/clips/142514-api-73.wav) |
| N-24 | bn-IN | গত 2021 CM মমতা জিতেছেন। | none | গত দুই হাজার একুশ সেন্টিমিটার মমতা জিতেছেন | [142514-api-74.wav](../../out/findings/F63/clips/142514-api-74.wav) |
| N-24 | bn-IN | আমাদের 3 HR ম্যানেজার চাই। | none | আমাদের তিন আওয়ার ম্যানেজার চাই | [142514-api-75.wav](../../out/findings/F63/clips/142514-api-75.wav) |
| N-24 | bn-IN | গত 2021 CM মমতা জিতেছেন। | none | গত দুই হাজার একুশ সেন্টিমিটার মমতা জিতেছেন। | [142514-api-76.wav](../../out/findings/F63/clips/142514-api-76.wav) |
| N-24 | bn-IN | আমাদের 3 HR ম্যানেজার চাই। | none | আমাদের তিন আওয়ার ম্যানেজার চাই। | [142514-api-77.wav](../../out/findings/F63/clips/142514-api-77.wav) |
| N-25 | mr-IN | साल 2022 CM शिंदे आले. | none | साल दोन हजार बावीस सेंटीमीटर शिंदे आले | [142514-api-78.wav](../../out/findings/F63/clips/142514-api-78.wav) |
| N-25 | mr-IN | आम्हाला 3 HR मॅनेजर हवेत. | none | आम्हाला तीन अवर मॅनेजर हवेत | [142514-api-79.wav](../../out/findings/F63/clips/142514-api-79.wav) |
| N-25 | mr-IN | साल 2022 CM शिंदे आले. | none | साल दोन हजार बावीस सेंटीमीटरले | [142514-api-80.wav](../../out/findings/F63/clips/142514-api-80.wav) |
| N-25 | mr-IN | आम्हाला 3 HR मॅनेजर हवेत. | none | आम्हाला तीन आवर मॅनेजर हवेत | [142514-api-81.wav](../../out/findings/F63/clips/142514-api-81.wav) |
| N-26 | kn-IN | ಕಳೆದ 2023 CM ಸಿದ್ದರಾಮಯ್ಯ ಗೆದ್ದರು. | none | ಕಳೆದ ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತ್ಮೂರು ಸೆಂಟಿಮೀಟರ್ ಸಿದ್ದರಾಮಯ್ಯ ಗೆದ್ದರು | [142514-api-82.wav](../../out/findings/F63/clips/142514-api-82.wav) |
| N-26 | kn-IN | ನಮಗೆ 3 HR ಮ್ಯಾನೇಜರ್ ಬೇಕು. | none | ನಮಗೆ ಮೂರು ಅವರ್ ಮ್ಯಾನೇಜರ್ ಬೇಕು | [142514-api-83.wav](../../out/findings/F63/clips/142514-api-83.wav) |
| N-26 | kn-IN | ಕಳೆದ 2023 CM ಸಿದ್ದರಾಮಯ್ಯ ಗೆದ್ದರು. | none | ಕಳೆದ ಎರಡು ಸಾವಿರದ ಇಪ್ಪತ್ತ್ಮೂರು ಸೆಂಟಿಮೀಟರ್ ಸಿದ್ದರಾಮಯ್ಯ ಗೆದ್ದರು | [142514-api-84.wav](../../out/findings/F63/clips/142514-api-84.wav) |
| N-26 | kn-IN | ನಮಗೆ 3 HR ಮ್ಯಾನೇಜರ್ ಬೇಕು. | none | ನಮಗೆ ಮೂರು ಅವರ್ ಮ್ಯಾನೇಜರ್ ಬೇಕು | [142514-api-85.wav](../../out/findings/F63/clips/142514-api-85.wav) |
| N-27 | gu-IN | ગયા 2022 CM પટેલ જીત્યા. | none | ગયા બે હજાર બાવીસ સેન્ટીમીટર પટેલ જીત્યા | [142514-api-86.wav](../../out/findings/F63/clips/142514-api-86.wav) |
| N-27 | gu-IN | અમને 3 HR મેનેજર જોઈએ. | none | અમને ત્રણ આવર મેનેજર જોઈએ | [142514-api-87.wav](../../out/findings/F63/clips/142514-api-87.wav) |
| N-27 | gu-IN | ગયા 2022 CM પટેલ જીત્યા. | none | ગયા બે હજાર બાવીસ સેન્ટિનિટર પટેલ જીત્યા | [142514-api-88.wav](../../out/findings/F63/clips/142514-api-88.wav) |
| N-27 | gu-IN | અમને 3 HR મેનેજર જોઈએ. | none | અમને ત્રણ આવર મેનેજર જોઈએ | [142514-api-89.wav](../../out/findings/F63/clips/142514-api-89.wav) |

## F64. 5 MV is said as five millivolt

**Severity: High.** MV (megavolt) and MA (megaampere) are said as milli, an error of a billion times. MV: English with two voices, and hi, ta, te, bn, kn, mr with one, repeated. MA: English only. MPa, MHz and kPa are right.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517298528-1` (2026-12-29-093818-api-live). Every request and reply: [F64/evidence.json](F64/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-12 | en-IN | The laser is 5 mW strong. | none | The laser is five m w strong | [093226-api-54.wav](../../out/findings/F64/clips/093226-api-54.wav) |
| N-12 | en-IN | The plant is 5 MW strong. | none | The plant is five m w strong | [093226-api-55.wav](../../out/findings/F64/clips/093226-api-55.wav) |
| N-12 | en-IN | The signal is 5 mV now. | none | The signal is five millivolt now. | [093226-api-56.wav](../../out/findings/F64/clips/093226-api-56.wav) |
| N-12 | en-IN | The line is 5 MV now. | none | The line is five millivolt now. | [093226-api-57.wav](../../out/findings/F64/clips/093226-api-57.wav) |
| N-12 | en-IN | The file is 5 Mb big. | none | The file is five m b big | [093226-api-58.wav](../../out/findings/F64/clips/093226-api-58.wav) |
| N-12 | en-IN | The file is 5 MB big. | none | The file is five m b big | [093226-api-59.wav](../../out/findings/F64/clips/093226-api-59.wav) |
| N-9 | en-IN | The line is 5 MV strong. | none | The line is five millivolt strong. | [093818-api-49.wav](../../out/findings/F64/clips/093818-api-49.wav) |
| N-9 | en-IN | The fault was 2 MA here. | none | The fault was two amperes here. | [093818-api-50.wav](../../out/findings/F64/clips/093818-api-50.wav) |
| N-9 | en-IN | The tank holds 10 MPa now. | none | The tank holds ten megapascal now. | [093818-api-51.wav](../../out/findings/F64/clips/093818-api-51.wav) |
| N-9 | en-IN | The line is 5 MV strong. | none | The line is five millivolts strong. | [093818-api-52.wav](../../out/findings/F64/clips/093818-api-52.wav) |
| N-9 | en-IN | The fault was 2 MA here. | none | The fault was two milliampere here. | [093818-api-53.wav](../../out/findings/F64/clips/093818-api-53.wav) |
| N-9 | en-IN | The tank holds 10 MPa now. | none | The tank holds ten megapascal now. | [093818-api-54.wav](../../out/findings/F64/clips/093818-api-54.wav) |
| N-10 | en-IN | Tune to 98 MHz now. | none | Tuned to ninety eight megahertz now. | [093818-api-61.wav](../../out/findings/F64/clips/093818-api-61.wav) |
| N-10 | en-IN | The plant makes 2 GW now. | none | The plant makes two G W now. | [093818-api-62.wav](../../out/findings/F64/clips/093818-api-62.wav) |
| N-10 | en-IN | The heater is 2 KW. | none | The heater is two kilowatt | [093818-api-63.wav](../../out/findings/F64/clips/093818-api-63.wav) |
| N-10 | en-IN | It needs 230 V and 5 A. | none | It needs two hundred and thirty V and five A. | [093818-api-64.wav](../../out/findings/F64/clips/093818-api-64.wav) |
| N-10 | en-IN | Pressure is 30 kPa. | none | Pressure is thirty kilopascal. | [093818-api-65.wav](../../out/findings/F64/clips/093818-api-65.wav) |
| N-10 | en-IN | Use a 5 MΩ resistor. | none | Use a five M omega resistor. | [093818-api-66.wav](../../out/findings/F64/clips/093818-api-66.wav) |
| N-12 | hi-IN | लाइन 5 MV की है। | none | लाइन पाँच मिलीवोल्ट की है। | [093818-api-68.wav](../../out/findings/F64/clips/093818-api-68.wav) |
| N-12 | hi-IN | लाइन 5 mV की है। | none | लाइन पाँच मिलीवोल्ट की है। | [093818-api-69.wav](../../out/findings/F64/clips/093818-api-69.wav) |
| N-13 | ta-IN | இந்த லைன் 5 MV ஆகும். | none | இந்த லைன் ஐந்து மில்லி வோல்ட் ஆகும் | [093818-api-72.wav](../../out/findings/F64/clips/093818-api-72.wav) |
| N-13 | ta-IN | இந்த லைன் 5 mV ஆகும். | none | இந்த லைன் ஐந்து மில்லி வோல்ட் ஆகும் | [093818-api-73.wav](../../out/findings/F64/clips/093818-api-73.wav) |
| N-14 | te-IN | ఈ లైన్ 5 MV ఉంది. | none | ఈ లైన్ ఐదు మిల్లీ వోల్ట్ ఉంది | [093818-api-76.wav](../../out/findings/F64/clips/093818-api-76.wav) |
| N-14 | te-IN | ఈ లైన్ 5 mV ఉంది. | none | ఈ లైన్ ఐదు మిల్లీవోల్ట్ ఉంది | [093818-api-77.wav](../../out/findings/F64/clips/093818-api-77.wav) |
| N-15 | bn-IN | এই লাইন 5 MV এর। | none | এই লাইন পাঁচ মিলিবোল্টের | [093818-api-80.wav](../../out/findings/F64/clips/093818-api-80.wav) |
| N-15 | bn-IN | এই লাইন 5 mV এর। | none | এই লাইন পাঁচ মিলিবোল্টের। | [093818-api-81.wav](../../out/findings/F64/clips/093818-api-81.wav) |
| N-16 | kn-IN | ಈ ಲೈನ್ 5 MV ಇದೆ. | none | ಈ ಲೈನ್ ಐದು ಮಿಲಿ ವೋಲ್ಟ್ ಇದೆ | [093818-api-84.wav](../../out/findings/F64/clips/093818-api-84.wav) |
| N-16 | kn-IN | ಈ ಲೈನ್ 5 mV ಇದೆ. | none | ಈ ಲೈನ್ ಐದು ಮಿಲಿ ವೋಲ್ಟ್ ಇದೆ | [093818-api-85.wav](../../out/findings/F64/clips/093818-api-85.wav) |
| N-17 | mr-IN | ही लाइन 5 MV ची आहे. | none | ही लाईन पाच मिलीव्होल्टची आहे | [093818-api-88.wav](../../out/findings/F64/clips/093818-api-88.wav) |
| N-17 | mr-IN | ही लाइन 5 mV ची आहे. | none | ही लाईन पाच मिलीवोल्टची आहे | [093818-api-89.wav](../../out/findings/F64/clips/093818-api-89.wav) |

## F65. A date range spells out the day: 20-25 March is two zero T W E N T Y fifth March

**Severity: High.** 'The office is shut 20-25 March' is said as 'two zero T W E N T Y fifth March', '10-12 June 2026' as 'one zero T W E L F T H June', 'March 5-8' as 'fifth M A R C H eight'. English, two voices, repeated. '20 to 25 March' is right.

Source runs: `skill-1798533416438-1` (2026-12-29-140656-api-live), `skill-1798534026019-1` (2026-12-29-141706-api-live). Every request and reply: [F65/evidence.json](F65/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-8 | en-IN | Shut from 20-25 March. | none | Shut from two zero T W E N T Y fifth March | [140656-api-62.wav](../../out/findings/F65/clips/140656-api-62.wav) |
| N-8 | en-IN | Leave: 5 Jan-10 Jan. | none | Leave fifth january tenth january | [140656-api-63.wav](../../out/findings/F65/clips/140656-api-63.wav) |
| N-8 | en-IN | Exams on 10-12 March 2026. | none | Exams on one zero t w e l f t h March twenty twenty six | [140656-api-64.wav](../../out/findings/F65/clips/140656-api-64.wav) |
| N-8 | en-IN | Open 5th-10th only. | none | Open fifth tenth only | [140656-api-65.wav](../../out/findings/F65/clips/140656-api-65.wav) |
| N-8 | en-IN | Camp: March 5-8 here. | none | Camp fifth m a r c h h here | [140656-api-66.wav](../../out/findings/F65/clips/140656-api-66.wav) |
| N-8 | en-IN | Shut from 20 to 25 March. | none | Shut from twenty to twenty-fifth March. | [140656-api-67.wav](../../out/findings/F65/clips/140656-api-67.wav) |
| N-32 | en-IN | The office is shut 20-25 March. | none | The office is shut two zero T W E N T Y fifth March | [141706-api-112.wav](../../out/findings/F65/clips/141706-api-112.wav) |
| N-32 | en-IN | The camp is on March 5-8 here. | none | The camp is on fifth M A R C H eight here. | [141706-api-113.wav](../../out/findings/F65/clips/141706-api-113.wav) |
| N-32 | en-IN | Exams run 10-12 June 2026. | none | Exams Run one zero T W E L F T H June twenty twenty six | [141706-api-114.wav](../../out/findings/F65/clips/141706-api-114.wav) |
| N-32 | en-IN | The office is shut 20-25 March. | none | The office is shut two zero T W E N T Y fifth March | [141706-api-115.wav](../../out/findings/F65/clips/141706-api-115.wav) |
| N-32 | en-IN | The camp is on March 5-8 here. | none | The camp is on fifth M A R C H eight here. | [141706-api-116.wav](../../out/findings/F65/clips/141706-api-116.wav) |
| N-32 | en-IN | Exams run 10-12 June 2026. | none | Exams Run one zero T W E L F T H June twenty twenty six | [141706-api-117.wav](../../out/findings/F65/clips/141706-api-117.wav) |
| N-33 | en-IN | Come on 5,6 March. | none | Come on five sixth March | [141706-api-124.wav](../../out/findings/F65/clips/141706-api-124.wav) |
| N-33 | en-IN | Come on 5/6 March. | none | Come on five by sixth March | [141706-api-125.wav](../../out/findings/F65/clips/141706-api-125.wav) |
| N-33 | en-IN | Come on 5 & 6 March. | none | Come on five and sixth march | [141706-api-126.wav](../../out/findings/F65/clips/141706-api-126.wav) |
| N-33 | en-IN | Come on 5-March-2026. | none | Come on fifth March twenty twenty six. | [141706-api-127.wav](../../out/findings/F65/clips/141706-api-127.wav) |
| N-33 | en-IN | Stay 01/02/2026-05/02/2026. | none | Stay first February twenty twenty six fifth February twenty twenty six | [141706-api-128.wav](../../out/findings/F65/clips/141706-api-128.wav) |
| N-33 | en-IN | Stay 5 March-10 March. | none | Stay fifth march tenth march | [141706-api-129.wav](../../out/findings/F65/clips/141706-api-129.wav) |

## F66. A dose range is said digit by digit: 5-10 mg is five one zero m g

**Severity: Critical.** 'Take 5-10 mg at night' is said as 'five one zero mg', which sounds like five hundred ten. '5mg-10mg' is 'five m g one zero m g' and '10-15 min' is 'one zero one five min'. English with two voices, and Hindi. Extends F23 to doses and units.

Source runs: `skill-1798533416438-1` (2026-12-29-140656-api-live). Every request and reply: [F66/evidence.json](F66/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-7 | en-IN | Take 5-10 mg at night. | none | Take five one zero m g at night | [140656-api-50.wav](../../out/findings/F66/clips/140656-api-50.wav) |
| N-7 | en-IN | Take 5mg-10mg at night. | none | Take five m g one zero m g at night | [140656-api-51.wav](../../out/findings/F66/clips/140656-api-51.wav) |
| N-7 | en-IN | Give 2-3 ml of syrup. | none | Give two three ml of syrup | [140656-api-52.wav](../../out/findings/F66/clips/140656-api-52.wav) |
| N-7 | en-IN | Take 5-10 mg at night. | none | Take five one zero m g at night | [140656-api-53.wav](../../out/findings/F66/clips/140656-api-53.wav) |
| N-7 | en-IN | Take 5mg-10mg at night. | none | Take five G one zero M G at night | [140656-api-54.wav](../../out/findings/F66/clips/140656-api-54.wav) |
| N-7 | en-IN | Give 2-3 ml of syrup. | none | Give two three ml of syrup | [140656-api-55.wav](../../out/findings/F66/clips/140656-api-55.wav) |
| N-9 | en-IN | Rates rose 5%-10% now. | none | Rates rose five percent minus ten percent now | [140656-api-68.wav](../../out/findings/F66/clips/140656-api-68.wav) |
| N-9 | en-IN | Lose 5-10 kg slowly. | none | Lose five one zero kg slowly | [140656-api-69.wav](../../out/findings/F66/clips/140656-api-69.wav) |
| N-9 | en-IN | For ages 5-10 years. | none | For ages five tablespoons one zero years. | [140656-api-70.wav](../../out/findings/F66/clips/140656-api-70.wav) |
| N-9 | en-IN | Wait 10-15 min here. | none | Wheat one zero one five min here | [140656-api-71.wav](../../out/findings/F66/clips/140656-api-71.wav) |
| N-9 | en-IN | Boil for 5-7 minutes. | none | Boil for five seven minutes | [140656-api-72.wav](../../out/findings/F66/clips/140656-api-72.wav) |
| N-9 | en-IN | Walk 2-3 km daily. | none | Walk two three k m daily | [140656-api-73.wav](../../out/findings/F66/clips/140656-api-73.wav) |
| N-11 | hi-IN | रात को 5-10 mg लें। | none | रात को पाँच एक शून्य एम जी लें। | [140656-api-81.wav](../../out/findings/F66/clips/140656-api-81.wav) |
| N-11 | hi-IN | 20-25 मार्च तक बंद है। | none | बीस पच्चीस मार्च तक बंद है। | [140656-api-82.wav](../../out/findings/F66/clips/140656-api-82.wav) |
| N-11 | hi-IN | 10-15 मिनट रुकिए। | none | एक शून्य एक पाँच मिनट रुकिए। | [140656-api-83.wav](../../out/findings/F66/clips/140656-api-83.wav) |
| N-11 | hi-IN | 5-10 किलो वज़न घटाएं। | none | पाँच एक शून्य किलो वज़न घटाएँ। | [140656-api-84.wav](../../out/findings/F66/clips/140656-api-84.wav) |
| N-11 | hi-IN | रात को पाँच से दस मिलीग्राम लें। | none | रात को पाँच से दस मिलीग्राम लें। | [140656-api-85.wav](../../out/findings/F66/clips/140656-api-85.wav) |

## F67. Exp on a medicine pack is said as other letters

**Severity: High.** 'Exp: 05/2026' is said as 'X P zero five by twenty twenty six', and 'EXP 03/26' as 'E I R N T', 'A I R' or 'S I D'. English with two voices, and hi, ta, te. The wrong letters could be the transcriber, so listen.

Source runs: `skill-1798517298528-1` (2026-12-29-093818-api-live), `skill-1798517820983-1` (2026-12-29-094700-api-live). Every request and reply: [F67/evidence.json](F67/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-29 | en-IN | Exp: 05/2026. | none | A X P zero five by twenty twenty six | [093818-api-157.wav](../../out/findings/F67/clips/093818-api-157.wav) |
| N-29 | en-IN | EXP 03/26. | none | E I R N T zero three by twenty six | [093818-api-158.wav](../../out/findings/F67/clips/093818-api-158.wav) |
| N-29 | en-IN | Mfg. 11/2025. | none | M H eleven by twenty twenty five | [093818-api-159.wav](../../out/findings/F67/clips/093818-api-159.wav) |
| N-29 | en-IN | Use before 05/26. | none | Use before zero five by twenty six | [093818-api-160.wav](../../out/findings/F67/clips/093818-api-160.wav) |
| N-29 | en-IN | Best before JAN 2027. | none | Best before jan twenty twenty seven | [093818-api-161.wav](../../out/findings/F67/clips/093818-api-161.wav) |
| N-29 | en-IN | Expires in May 2026. | none | Expired in May twenty twenty six. | [093818-api-162.wav](../../out/findings/F67/clips/093818-api-162.wav) |
| N-25 | en-IN | Exp: 08/2026. | none | X P zero eight by twenty twenty six | [094700-api-134.wav](../../out/findings/F67/clips/094700-api-134.wav) |
| N-25 | en-IN | EXP 09/26. | none | A I R zero nine by twenty six | [094700-api-135.wav](../../out/findings/F67/clips/094700-api-135.wav) |
| N-25 | en-IN | Exp. date 04/2027. | none | X P Date zero four by twenty twenty seven | [094700-api-136.wav](../../out/findings/F67/clips/094700-api-136.wav) |
| N-25 | en-IN | Exp: 08/2026. | none | X P zero eight by twenty twenty six | [094700-api-137.wav](../../out/findings/F67/clips/094700-api-137.wav) |
| N-25 | en-IN | EXP 09/26. | none | X D R zero nine by twenty six | [094700-api-138.wav](../../out/findings/F67/clips/094700-api-138.wav) |
| N-25 | en-IN | Exp. date 04/2027. | none | X P D D dot four by twenty twenty seven | [094700-api-139.wav](../../out/findings/F67/clips/094700-api-139.wav) |
| N-26 | hi-IN | दवा की Exp 05/2026 है। | none | दवाकी एक्स पी शून्य पाँच बाई दो हज़ार छब्बीस है। | [094700-api-146.wav](../../out/findings/F67/clips/094700-api-146.wav) |
| N-26 | hi-IN | EXP 03/26 देख लें। | none | ए आई आर सी आर जी डी टी टी बाय छब्बीस देख लें। | [094700-api-147.wav](../../out/findings/F67/clips/094700-api-147.wav) |
| N-26 | hi-IN | दवा मई दो हज़ार छब्बीस तक ठीक है। | none | दवा मई दो हज़ार छब्बीस तक ठीक है। | [094700-api-148.wav](../../out/findings/F67/clips/094700-api-148.wav) |
| N-27 | ta-IN | மருந்து Exp 05/2026 ஆகும். | none | மருந்து எக்ஸ்பி பூஜ்ஜியம் ஐந்து பை இரண்டாயிரத்தி இருபத்து ஆறு ஆகும் | [094700-api-149.wav](../../out/findings/F67/clips/094700-api-149.wav) |
| N-27 | ta-IN | EXP 03/26 பார்க்கவும். | none | யார் ஜெட் பூஜ்ஜியம் மூன்று பை இருபத்து ஆறு பார்க்கவும் | [094700-api-150.wav](../../out/findings/F67/clips/094700-api-150.wav) |
| N-27 | ta-IN | மருந்து மே மாதம் வரை நல்லது. | none | மருந்து மே மாதம் வரை நல்லது | [094700-api-151.wav](../../out/findings/F67/clips/094700-api-151.wav) |
| N-28 | te-IN | మందు Exp 05/2026 ఉంది. | none | మందు ఎక్స్ పీ సున్నా ఐదు బై రెండువేల ఇరవై ఆరు ఉంది | [094700-api-152.wav](../../out/findings/F67/clips/094700-api-152.wav) |
| N-28 | te-IN | EXP 03/26 చూడండి. | none | ఎక్స్ఈఆర్ సున్నా మూడు బై ఇరవై ఆరు చూడండి | [094700-api-153.wav](../../out/findings/F67/clips/094700-api-153.wav) |
| N-28 | te-IN | మందు మే వరకు మంచిది. | none | మందు మే వరకు మంచిది | [094700-api-154.wav](../../out/findings/F67/clips/094700-api-154.wav) |

## F68. Marathi 10 वा. (10 o'clock) is said as tenth

**Severity: High.** 'सभा सकाळी 10 वा.' is said as 'दहावा' (tenth) or 'दहा वा', not 'दहा वाजता'. 'दु. 4 वा.' becomes 'दोन चारवा'. This is the usual way to write a time in Marathi notices. Two voices, repeated.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517298528-1` (2026-12-29-093818-api-live). Every request and reply: [F68/evidence.json](F68/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-21 | mr-IN | बैठक स. 10 वा. आहे. | none | बैठक स दहावा आहे | [093226-api-102.wav](../../out/findings/F68/clips/093226-api-102.wav) |
| N-21 | mr-IN | बैठक दु. 4 वा. आहे. | none | बैठक दोन चारवा आहे | [093226-api-103.wav](../../out/findings/F68/clips/093226-api-103.wav) |
| N-21 | mr-IN | बैठक सायं. 6 वा. आहे. | none | बैठक सायं सहावा आहे | [093226-api-104.wav](../../out/findings/F68/clips/093226-api-104.wav) |
| N-21 | mr-IN | औषध 5 मि.ग्रॅ. घ्या. | none | औषध पाच मिग्रॅ घ्या | [093226-api-105.wav](../../out/findings/F68/clips/093226-api-105.wav) |
| N-21 | mr-IN | बैठक सकाळी 10 वाजता आहे. | none | बैठक सकाळी दहा वाजता आहे | [093226-api-106.wav](../../out/findings/F68/clips/093226-api-106.wav) |
| N-18 | mr-IN | सभा सकाळी 10 वा. सुरू होईल. | none | सभा सकाळी दहावा सुरू होईल | [093818-api-92.wav](../../out/findings/F68/clips/093818-api-92.wav) |
| N-18 | mr-IN | डॉक्टर सायंकाळी 5 वा. येतील. | none | डॉक्टर सायंकाळी पाच वा येतील | [093818-api-93.wav](../../out/findings/F68/clips/093818-api-93.wav) |
| N-18 | mr-IN | औषध रात्री 9 वा. घ्या. | none | औषध रात्री नववा घ्या | [093818-api-94.wav](../../out/findings/F68/clips/093818-api-94.wav) |
| N-18 | mr-IN | सभा सकाळी 10 वा. सुरू होईल. | none | सभा सकाळी दहा वाज सुरू होईल | [093818-api-95.wav](../../out/findings/F68/clips/093818-api-95.wav) |
| N-18 | mr-IN | डॉक्टर सायंकाळी 5 वा. येतील. | none | डॉक्टर सायंकाळी पाच वा येतील | [093818-api-96.wav](../../out/findings/F68/clips/093818-api-96.wav) |
| N-18 | mr-IN | औषध रात्री 9 वा. घ्या. | none | औषध रात्री नऊवा घ्या | [093818-api-97.wav](../../out/findings/F68/clips/093818-api-97.wav) |
| N-19 | mr-IN | सभा दु. 3:30 वा. आहे. | none | सव्वादू तीन वाजून तीस मिनिटे वा आहे | [093818-api-104.wav](../../out/findings/F68/clips/093818-api-104.wav) |
| N-19 | mr-IN | सभा दि. 5 जानेवारी रोजी आहे. | none | सभा दी पाच जानेवारी रोजी आहे | [093818-api-105.wav](../../out/findings/F68/clips/093818-api-105.wav) |
| N-19 | mr-IN | खोली क्र. 5 रिकामी आहे. | none | खोली क्र पाच रिकामी आहे | [093818-api-106.wav](../../out/findings/F68/clips/093818-api-106.wav) |
| N-19 | mr-IN | सभा सकाळी 10 वा सुरू होईल. | none | सभा सकाळी दहावा सुरू होईल | [093818-api-107.wav](../../out/findings/F68/clips/093818-api-107.wav) |
| N-19 | mr-IN | सभा 10.30 वा. आहे. | none | सव्वा दहा पॉईंट तीन शून्य व आहे | [093818-api-108.wav](../../out/findings/F68/clips/093818-api-108.wav) |
| N-19 | mr-IN | सभा सकाळी दहा वाजता सुरू होईल. | none | सभा सकाळी दहा वाजता सुरू होईल | [093818-api-109.wav](../../out/findings/F68/clips/093818-api-109.wav) |

## F69. Short forms in local script are said as made-up sounds

**Severity: Medium.** Tamil '500 மி.கி.' (mg) is heard as 'மிக்கி', 'மு.ப.' (morning) as 'மூபா'; Telugu '9 గం.' (o'clock) as 'గమ్'; Kannada '9 ಗಂ.' as 'ಗನ್'; Bengali '5 মিঃলিঃ' (ml) as made-up words. One voice.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517298528-1` (2026-12-29-093818-api-live). Every request and reply: [F69/evidence.json](F69/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-20 | ta-IN | மருந்து 8:00 மு.ப. எடுக்கவும். | none | மருந்து எட்டு மணிக்கு மூபா எடுக்கவும் | [093226-api-96.wav](../../out/findings/F69/clips/093226-api-96.wav) |
| N-20 | ta-IN | கடை 9:00 பி.ப. மூடும். | none | கடை ஒன்பது மணிக்கு பிபி மூடும் | [093226-api-97.wav](../../out/findings/F69/clips/093226-api-97.wav) |
| N-20 | ta-IN | தூரம் 5 கி.மீ. ஆகும். | none | தூரம் ஐந்து கிசிமி ஆகும் | [093226-api-98.wav](../../out/findings/F69/clips/093226-api-98.wav) |
| N-20 | ta-IN | மருந்து 5 மி.கி. எடுக்கவும். | none | மருந்து ஐந்து மிக்கி எடுக்கவும் | [093226-api-99.wav](../../out/findings/F69/clips/093226-api-99.wav) |
| N-20 | ta-IN | மருந்து 5 மி.லி. கொடுக்கவும். | none | மருந்து ஐந்து மில்லி கொடுக்கவும் | [093226-api-100.wav](../../out/findings/F69/clips/093226-api-100.wav) |
| N-20 | ta-IN | மருந்து 8:00 முற்பகல் எடுக்கவும். | none | மருந்து எட்டு மணிக்கு முற்பகல் எடுக்கவும் | [093226-api-101.wav](../../out/findings/F69/clips/093226-api-101.wav) |
| N-20 | gu-IN | સભા સવારે 10 વા. છે. | none | સભા સવારે દસ વાજે | [093818-api-110.wav](../../out/findings/F69/clips/093818-api-110.wav) |
| N-20 | gu-IN | સભા તા. 5 જાન્યુઆરી છે. | none | સભાતા પાંચ જાન્યુઆરી છે | [093818-api-111.wav](../../out/findings/F69/clips/093818-api-111.wav) |
| N-20 | gu-IN | રૂમ નં. 5 ખાલી છે. | none | રૂમ નંબર પાંચ ખાલી છે | [093818-api-112.wav](../../out/findings/F69/clips/093818-api-112.wav) |
| N-20 | gu-IN | દવા 5 મિ.ગ્રા. લો. | none | દવા પાંચ મેગ્રા લો | [093818-api-113.wav](../../out/findings/F69/clips/093818-api-113.wav) |
| N-20 | gu-IN | દૂધ 5 મિ.લી. આપો. | none | દૂધ પાંચ મિલી આપો | [093818-api-114.wav](../../out/findings/F69/clips/093818-api-114.wav) |
| N-20 | gu-IN | સભા સવારે દસ વાગ્યે છે. | none | સભા સવારે દસ વાગ્યે છે | [093818-api-115.wav](../../out/findings/F69/clips/093818-api-115.wav) |
| N-21 | te-IN | సభ ఉ. 10 గం.లకు ఉంది. | none | సభవు పది గంలకు ఉంది | [093818-api-116.wav](../../out/findings/F69/clips/093818-api-116.wav) |
| N-21 | te-IN | మందు రా. 9 గం. వేసుకోండి. | none | మందురా తొమ్మిది గమ్ వేసుకోండి | [093818-api-117.wav](../../out/findings/F69/clips/093818-api-117.wav) |
| N-21 | te-IN | 20 ని. ఆగండి. | none | ఇరవైని ఆగండి | [093818-api-118.wav](../../out/findings/F69/clips/093818-api-118.wav) |
| N-21 | te-IN | మందు 5 మి.గ్రా. వేసుకోండి. | none | మందు ఐదు మిగ్రా వేసుకోండి | [093818-api-119.wav](../../out/findings/F69/clips/093818-api-119.wav) |
| N-21 | te-IN | ఊరు 5 కి.మీ. దూరం. | none | ఊరు ఐదు కిమీ దూరం | [093818-api-120.wav](../../out/findings/F69/clips/093818-api-120.wav) |
| N-21 | te-IN | సభ ఉదయం పది గంటలకు ఉంది. | none | సభ ఉదయం పది గంటలకు ఉంది | [093818-api-121.wav](../../out/findings/F69/clips/093818-api-121.wav) |
| N-22 | kn-IN | ಸಭೆ ಬೆ. 10 ಗಂ. ಇದೆ. | none | ಸಭೆ ಬೆ ಹತ್ತುಗಂ ಇದೆ | [093818-api-122.wav](../../out/findings/F69/clips/093818-api-122.wav) |
| N-22 | kn-IN | ಔಷಧಿ ರಾ. 9 ಗಂ. ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಔಷಧಿ ರಾ ಒಂಬತ್ತು ಗನ್ ತೆಗೆದುಕೊಳ್ಳಿ. | [093818-api-123.wav](../../out/findings/F69/clips/093818-api-123.wav) |
| N-22 | kn-IN | 20 ನಿ. ಕಾಯಿರಿ. | none | ಇಪ್ಪತ್ತು ನಿ ಕಾಯ್ರಿ | [093818-api-124.wav](../../out/findings/F69/clips/093818-api-124.wav) |
| N-22 | kn-IN | ಔಷಧಿ 5 ಮಿ.ಗ್ರಾಂ. ತೆಗೆದುಕೊಳ್ಳಿ. | none | ಔಷಧಿ ಐದು ಮಿಗ್ರಾಂ ತೆಗೆದುಕೊಳ್ಳಿ | [093818-api-125.wav](../../out/findings/F69/clips/093818-api-125.wav) |
| N-22 | kn-IN | ಊರು 5 ಕಿ.ಮೀ. ದೂರ. | none | ಊರು ಐದು ಕಿಮಿ ದೂರ | [093818-api-126.wav](../../out/findings/F69/clips/093818-api-126.wav) |
| N-22 | kn-IN | ಸಭೆ ಬೆಳಿಗ್ಗೆ ಹತ್ತು ಗಂಟೆಗೆ ಇದೆ. | none | ಸಭೆ ಬೆಳಿಗ್ಗೆ ಹತ್ತು ಗಂಟೆಗೆ ಇದೆ | [093818-api-127.wav](../../out/findings/F69/clips/093818-api-127.wav) |
| N-23 | ml-IN | ദൂരം 5 കി.മീ. ആണ്. | none | ദൂരം അഞ്ച് കി മീ ആണ് | [093818-api-128.wav](../../out/findings/F69/clips/093818-api-128.wav) |
| N-23 | ml-IN | മരുന്ന് 5 മി.ഗ്രാം. കഴിക്കൂ. | none | മരുന്ന് അഞ്ച് മിഗ്രാം കഴിക്കൂ | [093818-api-129.wav](../../out/findings/F69/clips/093818-api-129.wav) |
| N-23 | ml-IN | മരുന്ന് 5 മി.ലി. കൊടുക്കൂ. | none | മരുന്ന് അഞ്ച് മില്ലി കൊടുക്കൂ | [093818-api-130.wav](../../out/findings/F69/clips/093818-api-130.wav) |
| N-23 | ml-IN | അരി 5 കി.ഗ്രാം. വാങ്ങൂ. | none | അരി അഞ്ച് കിഗ്രാം വാങ്ങൂ | [093818-api-131.wav](../../out/findings/F69/clips/093818-api-131.wav) |
| N-23 | ml-IN | ദൂരം അഞ്ച് കിലോമീറ്റർ ആണ്. | none | ദൂരം അഞ്ച് കിലോമീറ്റർ ആണ് | [093818-api-132.wav](../../out/findings/F69/clips/093818-api-132.wav) |
| N-24 | ta-IN | காய்ச்சலுக்கு 500 மி.கி. எடுக்கவும். | none | காய்ச்சலுக்கு ஐநூறு மிகி எடுக்கவும் | [093818-api-133.wav](../../out/findings/F69/clips/093818-api-133.wav) |
| N-24 | ta-IN | ஊர் 12 கி.மீ. தூரம். | none | ஊர் பன்னிரண்டு கிப் கீமி தூரம் | [093818-api-134.wav](../../out/findings/F69/clips/093818-api-134.wav) |
| N-24 | ta-IN | அரிசி 25 கி.கி. வாங்கவும். | none | அரிசி இருபத்து ஐந்து கிகி வாங்கவும் | [093818-api-135.wav](../../out/findings/F69/clips/093818-api-135.wav) |
| N-24 | ta-IN | காய்ச்சலுக்கு 500 மி.கி. எடுக்கவும். | none | காய்ச்சலுக்கு ஐநூறு மிக்கி எடுக்கவும் | [093818-api-136.wav](../../out/findings/F69/clips/093818-api-136.wav) |
| N-24 | ta-IN | ஊர் 12 கி.மீ. தூரம். | none | ஊர் பன்னிரண்டு கிமீ தூரம் | [093818-api-137.wav](../../out/findings/F69/clips/093818-api-137.wav) |
| N-24 | ta-IN | அரிசி 25 கி.கி. வாங்கவும். | none | அரிசி இருபத்து ஐந்து கிக்கி வாங்கவும் | [093818-api-138.wav](../../out/findings/F69/clips/093818-api-138.wav) |
| N-26 | bn-IN | ওষুধ 5 মি.গ্রা. খান। | none | ওষুধ পাঁচ মিগ্রা খান | [093818-api-145.wav](../../out/findings/F69/clips/093818-api-145.wav) |
| N-26 | bn-IN | সিরাপ 5 মিঃলিঃ খান। | none | সিরাপ পাঁচেম সিরলি খান | [093818-api-146.wav](../../out/findings/F69/clips/093818-api-146.wav) |
| N-26 | bn-IN | চাল 5 কেঃজিঃ কিনুন। | none | চাল পাঁচ কেজি কিনুন | [093818-api-147.wav](../../out/findings/F69/clips/093818-api-147.wav) |
| N-26 | bn-IN | সভা তাং 5 জানুয়ারি। | none | সভতাং পাঁচ জানুয়ারি | [093818-api-148.wav](../../out/findings/F69/clips/093818-api-148.wav) |
| N-26 | bn-IN | ওষুধ পাঁচ মিলিগ্রাম খান। | none | ওষুধ পাঁচ মিলিগ্রাম খান | [093818-api-149.wav](../../out/findings/F69/clips/093818-api-149.wav) |

## F70. Bengali মিঃ (Mr) is heard as Miss, and মোঃ as another word (listen to confirm)

**Severity: Medium.** 'মিঃ দাস' is heard as 'মিস দাস' and 'মোঃ করিম' as 'ওমো করিম'. Two voices. 'ডাঃ সেন' is right, 'ডা: সেন' is not.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517298528-1` (2026-12-29-093818-api-live). Every request and reply: [F70/evidence.json](F70/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-18 | bn-IN | ডাঃ সেন এসেছেন। | none | ডক্টর সেন এসেছেন | [093226-api-89.wav](../../out/findings/F70/clips/093226-api-89.wav) |
| N-18 | bn-IN | ডা: সেন এসেছেন। | none | ডা সেন এসেছেন | [093226-api-90.wav](../../out/findings/F70/clips/093226-api-90.wav) |
| N-18 | bn-IN | মিঃ রায় ফোন করেছেন। | none | মিস রায় ফোন করেছেন। | [093226-api-91.wav](../../out/findings/F70/clips/093226-api-91.wav) |
| N-18 | bn-IN | হাসপাতাল 5 কিঃমিঃ দূরে। | none | হাসপাতাল পাঁচ কিমি দূরে | [093226-api-92.wav](../../out/findings/F70/clips/093226-api-92.wav) |
| N-18 | bn-IN | মোঃ রহিম এসেছেন। | none | ওমর রহিম এসেছেন | [093226-api-93.wav](../../out/findings/F70/clips/093226-api-93.wav) |
| N-18 | bn-IN | রুম নং 5 খালি। | none | রুম নং পাঁচ খালি | [093226-api-94.wav](../../out/findings/F70/clips/093226-api-94.wav) |
| N-25 | bn-IN | মিঃ দাস এসেছেন। | none | মিস দাস এসেছেন | [093818-api-139.wav](../../out/findings/F70/clips/093818-api-139.wav) |
| N-25 | bn-IN | মোঃ করিম ফোন করেছেন। | none | ওমো করিম ফোন করেছেন | [093818-api-140.wav](../../out/findings/F70/clips/093818-api-140.wav) |
| N-25 | bn-IN | ডা: রায় এসেছেন। | none | ডা রায় এসেছেন | [093818-api-141.wav](../../out/findings/F70/clips/093818-api-141.wav) |
| N-25 | bn-IN | মিঃ দাস এসেছেন। | none | মিস দাস এসেছেন। | [093818-api-142.wav](../../out/findings/F70/clips/093818-api-142.wav) |
| N-25 | bn-IN | মোঃ করিম ফোন করেছেন। | none | ওমো করিম ফোন করেছেন | [093818-api-143.wav](../../out/findings/F70/clips/093818-api-143.wav) |
| N-25 | bn-IN | ডা: রায় এসেছেন। | none | ডা রায় এসেছেন | [093818-api-144.wav](../../out/findings/F70/clips/093818-api-144.wav) |

## F71. A time typed as 5.30 is said as five point three zero

**Severity: Medium.** 'Come at 5.30 pm' and the same in all 11 languages is said as a decimal. This is a very common way to type a time in India. '5:30' is right. One voice.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517820983-1` (2026-12-29-094700-api-live). Every request and reply: [F71/evidence.json](F71/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-14 | en-IN | Come at 5.30 pm today. | none | Come at five point three zero p m today. | [093226-api-68.wav](../../out/findings/F71/clips/093226-api-68.wav) |
| N-14 | en-IN | The bus leaves at 10.15 am. | none | The bus leaves at ten point one five a m | [093226-api-69.wav](../../out/findings/F71/clips/093226-api-69.wav) |
| N-14 | en-IN | Dinner is at 6.05 pm. | none | Dinner is at six five p m | [093226-api-70.wav](../../out/findings/F71/clips/093226-api-70.wav) |
| N-14 | en-IN | We open at 9.00 am. | none | We open at nine point zero zero a m | [093226-api-71.wav](../../out/findings/F71/clips/093226-api-71.wav) |
| N-14 | en-IN | Come at 5:30 pm today. | none | Come at five thirty p m today. | [093226-api-72.wav](../../out/findings/F71/clips/093226-api-72.wav) |
| N-15 | hi-IN | शाम 5.30 बजे आइए। | none | शाम पाँच पॉइंट तीन शून्य बजे आइए। | [093226-api-73.wav](../../out/findings/F71/clips/093226-api-73.wav) |
| N-15 | hi-IN | बस 10.15 बजे चलेगी। | none | बस दस पॉइंट एक पाँच बजे चलेगी | [093226-api-74.wav](../../out/findings/F71/clips/093226-api-74.wav) |
| N-15 | hi-IN | क्लिनिक 9.00 बजे खुलेगा। | none | क्लिनिक नौ पॉइंट शून्य शून्य बजे खुलेगा। | [093226-api-75.wav](../../out/findings/F71/clips/093226-api-75.wav) |
| N-15 | hi-IN | रात 8.05 बजे दवा लें। | none | रात आठ पाँच बजे दवा लें। | [093226-api-76.wav](../../out/findings/F71/clips/093226-api-76.wav) |
| N-15 | hi-IN | शाम 5:30 बजे आइए। | none | शाम पाँच बजकर तीस मिनट। आइए। | [093226-api-77.wav](../../out/findings/F71/clips/093226-api-77.wav) |
| N-29 | ta-IN | கூட்டம் மாலை 5.30 மணிக்கு. | none | கூட்டம் மாலை ஐந்து பாயிண்ட் மூன்று பூஜ்ஜியம் மணிக்கு | [094700-api-155.wav](../../out/findings/F71/clips/094700-api-155.wav) |
| N-29 | ta-IN | பஸ் காலை 6.05 மணிக்கு. | none | பஸ் காலை ஆறு பாயிண்ட் பூஜ்ஜியம் ஐந்து மணிக்கு | [094700-api-156.wav](../../out/findings/F71/clips/094700-api-156.wav) |
| N-29 | ta-IN | கூட்டம் மாலை 5:30 மணிக்கு. | none | கூட்டம் மாலை ஐந்து மணி முப்பது நிமிடம் மணிக்கு | [094700-api-157.wav](../../out/findings/F71/clips/094700-api-157.wav) |
| N-30 | te-IN | సభ సాయంత్రం 5.30 గంటలకు. | none | సభా సాయంత్రం ఐదు పాయింట్ మూడు సున్నా గంటలకు | [094700-api-158.wav](../../out/findings/F71/clips/094700-api-158.wav) |
| N-30 | te-IN | బస్సు ఉదయం 6.05 గంటలకు. | none | బస్సు ఉదయం ఆరు పాయింట్ సున్నా ఐదు గంటలకు | [094700-api-159.wav](../../out/findings/F71/clips/094700-api-159.wav) |
| N-30 | te-IN | సభ సాయంత్రం 5:30 గంటలకు. | none | సభ సాయంత్రం ఐదు గంటల ముప్పై నిమిషాలు గంటలకు | [094700-api-160.wav](../../out/findings/F71/clips/094700-api-160.wav) |
| N-31 | bn-IN | সভা বিকেল 5.30 টায়। | none | সভা বিকেল পাঁচ পয়েন্ট তিন শূন্যটায় | [094700-api-161.wav](../../out/findings/F71/clips/094700-api-161.wav) |
| N-31 | bn-IN | বাস সকাল 6.05 টায়। | none | বাস সকাল ছয় পয়েন্ট শূন্য পাঁচটায় | [094700-api-162.wav](../../out/findings/F71/clips/094700-api-162.wav) |
| N-31 | bn-IN | সভা বিকেল 5:30 টায়। | none | সভাব বিকেল পাঁচটা ত্রিশ মিনিটটায় | [094700-api-163.wav](../../out/findings/F71/clips/094700-api-163.wav) |
| N-32 | mr-IN | सभा सायंकाळी 5.30 वाजता. | none | सभा सायंकाळी पाच पॉईंट तीन शून्य वाजता | [094700-api-164.wav](../../out/findings/F71/clips/094700-api-164.wav) |
| N-32 | mr-IN | बस सकाळी 6.05 वाजता. | none | बस सकाळी सहा पॉइंट शून्य पाच वाजता | [094700-api-165.wav](../../out/findings/F71/clips/094700-api-165.wav) |
| N-32 | mr-IN | सभा सायंकाळी 5:30 वाजता. | none | सभा सायंकाळी पाच वाजून तीस मिनिटे वाजता | [094700-api-166.wav](../../out/findings/F71/clips/094700-api-166.wav) |
| N-33 | gu-IN | સભા સાંજે 5.30 વાગ્યે. | none | સભા સાંજે પાંચ પોઇન્ટ ત્રણ શૂન્ય વાગ્યે | [094700-api-167.wav](../../out/findings/F71/clips/094700-api-167.wav) |
| N-33 | gu-IN | બસ સવારે 6.05 વાગ્યે. | none | બસ સવારે છ પોઇન્ટ શૂન્ય પાંચ વાગ્યે | [094700-api-168.wav](../../out/findings/F71/clips/094700-api-168.wav) |
| N-33 | gu-IN | સભા સાંજે 5:30 વાગ્યે. | none | સભા સાંજે પાંચ વાગે ત્રીસ મિનિટ વાગે | [094700-api-169.wav](../../out/findings/F71/clips/094700-api-169.wav) |
| N-34 | kn-IN | ಸಭೆ ಸಂಜೆ 5.30 ಗಂಟೆಗೆ. | none | ಸಭೆ ಸಂಜೆ ಐದು ಪಾಯಿಂಟ್ ಮೂರು ಸೊನ್ನೆ ಗಂಟೆಗೆ | [094700-api-170.wav](../../out/findings/F71/clips/094700-api-170.wav) |
| N-34 | kn-IN | ಬಸ್ ಬೆಳಿಗ್ಗೆ 6.05 ಗಂಟೆಗೆ. | none | ಬಸ್ಸು ಬೆಳಿಗ್ಗೆ ಆರು ಪಾಯಿಂಟ್ ಸೊನ್ನೆ ಐದು ಗಂಟೆಗೆ | [094700-api-171.wav](../../out/findings/F71/clips/094700-api-171.wav) |
| N-34 | kn-IN | ಸಭೆ ಸಂಜೆ 5:30 ಗಂಟೆಗೆ. | none | ಸಭೆ ಸಂಜೆ ಐದು ಗಂಟೆ ಮೂವತ್ತು ನಿಮಿಷ ಗಂಟೆಗೆ | [094700-api-172.wav](../../out/findings/F71/clips/094700-api-172.wav) |
| N-35 | ml-IN | യോഗം വൈകിട്ട് 5.30 മണിക്ക്. | none | യോഗം വൈകിട്ട് അഞ്ച് പോയിന്റ് മൂന്ന് പൂജ്യം മണിക്ക് | [094700-api-173.wav](../../out/findings/F71/clips/094700-api-173.wav) |
| N-35 | ml-IN | ബസ് രാവിലെ 6.05 മണിക്ക്. | none | ബസ് രാവിലെ ആറ് പോയിന്റ് പൂജ്യം അഞ്ച് മണിക്ക് | [094700-api-174.wav](../../out/findings/F71/clips/094700-api-174.wav) |
| N-35 | ml-IN | യോഗം വൈകിട്ട് 5:30 മണിക്ക്. | none | യോഗം വൈകിട്ട് അഞ്ച് മണി മുപ്പത് മിനിറ്റ് മണിക്ക് | [094700-api-175.wav](../../out/findings/F71/clips/094700-api-175.wav) |
| N-36 | pa-IN | ਮੀਟਿੰਗ ਸ਼ਾਮ 5.30 ਵਜੇ। | none | ਮੀਟਿੰਗ ਸ਼ਾਮ ਪੰਜ ਪੁਆਇੰਟ ਤਿੰਨ ਸਿਫ਼ਰ ਵਜੇ। | [094700-api-176.wav](../../out/findings/F71/clips/094700-api-176.wav) |
| N-36 | pa-IN | ਬੱਸ ਸਵੇਰੇ 6.05 ਵਜੇ। | none | ਬੱਸ ਸਵੇਰੇ ਛੇ ਪੁਆਇੰਟ ਸਿਫ਼ਰ ਪੰਜ ਵਜੇ। | [094700-api-177.wav](../../out/findings/F71/clips/094700-api-177.wav) |
| N-36 | pa-IN | ਮੀਟਿੰਗ ਸ਼ਾਮ 5:30 ਵਜੇ। | none | ਮੀਟਿੰਗ ਸ਼ਾਮ ਪੰਜ ਵੱਜ ਕੇ ਤੀਹ ਮਿੰਟ ਵਜੇ। | [094700-api-178.wav](../../out/findings/F71/clips/094700-api-178.wav) |
| N-37 | od-IN | ସଭା ସନ୍ଧ୍ୟା 5.30 ଟାରେ। | none | ସଭା ସନ୍ଧ୍ୟା ପାଞ୍ଚ ପଏଣ୍ଟ ତିନି ଶୂନଟାରେ | [094700-api-179.wav](../../out/findings/F71/clips/094700-api-179.wav) |
| N-37 | od-IN | ବସ୍ ସକାଳ 6.05 ଟାରେ। | none | ବସ୍ ସକାଳ ଛଅ ପଏଣ୍ଟ ଶୂନ ପାଞ୍ଚଟାରେ | [094700-api-180.wav](../../out/findings/F71/clips/094700-api-180.wav) |
| N-37 | od-IN | ସଭା ସନ୍ଧ୍ୟା 5:30 ଟାରେ। | none | ସଭା ସନ୍ଧ୍ୟା ପାଞ୍ଚଟା ତିରିଶ ମିନିଟ୍ ଟାରେ | [094700-api-181.wav](../../out/findings/F71/clips/094700-api-181.wav) |

## F72. 5:30 with the local word for o'clock says o'clock twice

**Severity: Medium.** Tamil '5:30 மணிக்கு' is said as 'ஐந்து மணி முப்பது நிமிடம் மணிக்கு'. The same in te, bn, mr, gu, kn, ml, pa and od. Hindi is right. One voice.

Source runs: `skill-1798517820983-1` (2026-12-29-094700-api-live). Every request and reply: [F72/evidence.json](F72/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-29 | ta-IN | கூட்டம் மாலை 5.30 மணிக்கு. | none | கூட்டம் மாலை ஐந்து பாயிண்ட் மூன்று பூஜ்ஜியம் மணிக்கு | [094700-api-155.wav](../../out/findings/F72/clips/094700-api-155.wav) |
| N-29 | ta-IN | பஸ் காலை 6.05 மணிக்கு. | none | பஸ் காலை ஆறு பாயிண்ட் பூஜ்ஜியம் ஐந்து மணிக்கு | [094700-api-156.wav](../../out/findings/F72/clips/094700-api-156.wav) |
| N-29 | ta-IN | கூட்டம் மாலை 5:30 மணிக்கு. | none | கூட்டம் மாலை ஐந்து மணி முப்பது நிமிடம் மணிக்கு | [094700-api-157.wav](../../out/findings/F72/clips/094700-api-157.wav) |
| N-30 | te-IN | సభ సాయంత్రం 5.30 గంటలకు. | none | సభా సాయంత్రం ఐదు పాయింట్ మూడు సున్నా గంటలకు | [094700-api-158.wav](../../out/findings/F72/clips/094700-api-158.wav) |
| N-30 | te-IN | బస్సు ఉదయం 6.05 గంటలకు. | none | బస్సు ఉదయం ఆరు పాయింట్ సున్నా ఐదు గంటలకు | [094700-api-159.wav](../../out/findings/F72/clips/094700-api-159.wav) |
| N-30 | te-IN | సభ సాయంత్రం 5:30 గంటలకు. | none | సభ సాయంత్రం ఐదు గంటల ముప్పై నిమిషాలు గంటలకు | [094700-api-160.wav](../../out/findings/F72/clips/094700-api-160.wav) |
| N-31 | bn-IN | সভা বিকেল 5.30 টায়। | none | সভা বিকেল পাঁচ পয়েন্ট তিন শূন্যটায় | [094700-api-161.wav](../../out/findings/F72/clips/094700-api-161.wav) |
| N-31 | bn-IN | বাস সকাল 6.05 টায়। | none | বাস সকাল ছয় পয়েন্ট শূন্য পাঁচটায় | [094700-api-162.wav](../../out/findings/F72/clips/094700-api-162.wav) |
| N-31 | bn-IN | সভা বিকেল 5:30 টায়। | none | সভাব বিকেল পাঁচটা ত্রিশ মিনিটটায় | [094700-api-163.wav](../../out/findings/F72/clips/094700-api-163.wav) |
| N-32 | mr-IN | सभा सायंकाळी 5.30 वाजता. | none | सभा सायंकाळी पाच पॉईंट तीन शून्य वाजता | [094700-api-164.wav](../../out/findings/F72/clips/094700-api-164.wav) |
| N-32 | mr-IN | बस सकाळी 6.05 वाजता. | none | बस सकाळी सहा पॉइंट शून्य पाच वाजता | [094700-api-165.wav](../../out/findings/F72/clips/094700-api-165.wav) |
| N-32 | mr-IN | सभा सायंकाळी 5:30 वाजता. | none | सभा सायंकाळी पाच वाजून तीस मिनिटे वाजता | [094700-api-166.wav](../../out/findings/F72/clips/094700-api-166.wav) |
| N-33 | gu-IN | સભા સાંજે 5.30 વાગ્યે. | none | સભા સાંજે પાંચ પોઇન્ટ ત્રણ શૂન્ય વાગ્યે | [094700-api-167.wav](../../out/findings/F72/clips/094700-api-167.wav) |
| N-33 | gu-IN | બસ સવારે 6.05 વાગ્યે. | none | બસ સવારે છ પોઇન્ટ શૂન્ય પાંચ વાગ્યે | [094700-api-168.wav](../../out/findings/F72/clips/094700-api-168.wav) |
| N-33 | gu-IN | સભા સાંજે 5:30 વાગ્યે. | none | સભા સાંજે પાંચ વાગે ત્રીસ મિનિટ વાગે | [094700-api-169.wav](../../out/findings/F72/clips/094700-api-169.wav) |
| N-34 | kn-IN | ಸಭೆ ಸಂಜೆ 5.30 ಗಂಟೆಗೆ. | none | ಸಭೆ ಸಂಜೆ ಐದು ಪಾಯಿಂಟ್ ಮೂರು ಸೊನ್ನೆ ಗಂಟೆಗೆ | [094700-api-170.wav](../../out/findings/F72/clips/094700-api-170.wav) |
| N-34 | kn-IN | ಬಸ್ ಬೆಳಿಗ್ಗೆ 6.05 ಗಂಟೆಗೆ. | none | ಬಸ್ಸು ಬೆಳಿಗ್ಗೆ ಆರು ಪಾಯಿಂಟ್ ಸೊನ್ನೆ ಐದು ಗಂಟೆಗೆ | [094700-api-171.wav](../../out/findings/F72/clips/094700-api-171.wav) |
| N-34 | kn-IN | ಸಭೆ ಸಂಜೆ 5:30 ಗಂಟೆಗೆ. | none | ಸಭೆ ಸಂಜೆ ಐದು ಗಂಟೆ ಮೂವತ್ತು ನಿಮಿಷ ಗಂಟೆಗೆ | [094700-api-172.wav](../../out/findings/F72/clips/094700-api-172.wav) |
| N-35 | ml-IN | യോഗം വൈകിട്ട് 5.30 മണിക്ക്. | none | യോഗം വൈകിട്ട് അഞ്ച് പോയിന്റ് മൂന്ന് പൂജ്യം മണിക്ക് | [094700-api-173.wav](../../out/findings/F72/clips/094700-api-173.wav) |
| N-35 | ml-IN | ബസ് രാവിലെ 6.05 മണിക്ക്. | none | ബസ് രാവിലെ ആറ് പോയിന്റ് പൂജ്യം അഞ്ച് മണിക്ക് | [094700-api-174.wav](../../out/findings/F72/clips/094700-api-174.wav) |
| N-35 | ml-IN | യോഗം വൈകിട്ട് 5:30 മണിക്ക്. | none | യോഗം വൈകിട്ട് അഞ്ച് മണി മുപ്പത് മിനിറ്റ് മണിക്ക് | [094700-api-175.wav](../../out/findings/F72/clips/094700-api-175.wav) |
| N-36 | pa-IN | ਮੀਟਿੰਗ ਸ਼ਾਮ 5.30 ਵਜੇ। | none | ਮੀਟਿੰਗ ਸ਼ਾਮ ਪੰਜ ਪੁਆਇੰਟ ਤਿੰਨ ਸਿਫ਼ਰ ਵਜੇ। | [094700-api-176.wav](../../out/findings/F72/clips/094700-api-176.wav) |
| N-36 | pa-IN | ਬੱਸ ਸਵੇਰੇ 6.05 ਵਜੇ। | none | ਬੱਸ ਸਵੇਰੇ ਛੇ ਪੁਆਇੰਟ ਸਿਫ਼ਰ ਪੰਜ ਵਜੇ। | [094700-api-177.wav](../../out/findings/F72/clips/094700-api-177.wav) |
| N-36 | pa-IN | ਮੀਟਿੰਗ ਸ਼ਾਮ 5:30 ਵਜੇ। | none | ਮੀਟਿੰਗ ਸ਼ਾਮ ਪੰਜ ਵੱਜ ਕੇ ਤੀਹ ਮਿੰਟ ਵਜੇ। | [094700-api-178.wav](../../out/findings/F72/clips/094700-api-178.wav) |
| N-37 | od-IN | ସଭା ସନ୍ଧ୍ୟା 5.30 ଟାରେ। | none | ସଭା ସନ୍ଧ୍ୟା ପାଞ୍ଚ ପଏଣ୍ଟ ତିନି ଶୂନଟାରେ | [094700-api-179.wav](../../out/findings/F72/clips/094700-api-179.wav) |
| N-37 | od-IN | ବସ୍ ସକାଳ 6.05 ଟାରେ। | none | ବସ୍ ସକାଳ ଛଅ ପଏଣ୍ଟ ଶୂନ ପାଞ୍ଚଟାରେ | [094700-api-180.wav](../../out/findings/F72/clips/094700-api-180.wav) |
| N-37 | od-IN | ସଭା ସନ୍ଧ୍ୟା 5:30 ଟାରେ। | none | ସଭା ସନ୍ଧ୍ୟା ପାଞ୍ଚଟା ତିରିଶ ମିନିଟ୍ ଟାରେ | [094700-api-181.wav](../../out/findings/F72/clips/094700-api-181.wav) |

## F73. A count of ten digits is said digit by digit

**Severity: High.** 'India has 1428000000 people' is said as 'one four two eight zero zero ...', like a phone number. The same number with rupees is right. English, one voice, three sentences.

Source runs: `skill-1798517820983-1` (2026-12-29-094700-api-live), `skill-1798533416438-1` (2026-12-29-140656-api-live). Every request and reply: [F73/evidence.json](F73/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-17 | en-IN | India has 1428000000 people. | none | India has one four two eight zero zero zero zero zero zero people | [094700-api-80.wav](../../out/findings/F73/clips/094700-api-80.wav) |
| N-17 | en-IN | The loan is 4500000 rupees. | none | The loan is forty five lakh rupees. | [094700-api-81.wav](../../out/findings/F73/clips/094700-api-81.wav) |
| N-17 | en-IN | It is 384400 km away. | none | It is three lakh eighty four thousand four hundred kilometer away. | [094700-api-82.wav](../../out/findings/F73/clips/094700-api-82.wav) |
| N-17 | en-IN | The firm lost 9000000000 rupees. | none | The firm lost nine hundred crore rupees | [094700-api-83.wav](../../out/findings/F73/clips/094700-api-83.wav) |
| N-17 | en-IN | We sold 600028 masks. | none | We sold six hundred thousand and twenty eight masks | [094700-api-84.wav](../../out/findings/F73/clips/094700-api-84.wav) |
| N-17 | en-IN | The camp fed 98765 people. | none | The camp fed ninety eight thousand seven hundred and sixty five people. | [094700-api-85.wav](../../out/findings/F73/clips/094700-api-85.wav) |
| N-30 | en-IN | The world has 8200000000 people. | none | The world has eight two zero zero zero zero zero zero people | [140656-api-165.wav](../../out/findings/F73/clips/140656-api-165.wav) |
| N-30 | en-IN | The fund is 1500000000 rupees. | none | The fund is one hundred and fifty crore rupees. | [140656-api-166.wav](../../out/findings/F73/clips/140656-api-166.wav) |
| N-30 | en-IN | Pay ₹1428000000 in all. | none | Pay one hundred and forty two crore eighty lakh rupees in all. | [140656-api-167.wav](../../out/findings/F73/clips/140656-api-167.wav) |
| N-30 | en-IN | It lost 2345678901 dollars. | none | It lost two three four five six seven eight nine zero one dollars | [140656-api-168.wav](../../out/findings/F73/clips/140656-api-168.wav) |
| N-30 | en-IN | The fund is one hundred fifty crore rupees. | none | The fund is one hundred fifty crore rupees. | [140656-api-169.wav](../../out/findings/F73/clips/140656-api-169.wav) |

## F74. $3bn is said as three US dollars B N

**Severity: High.** The word billion is lost. 'US$50' is said as 'U S fifty US dollars'. English, one voice, repeated. '$5M' and '₹20 crore' are right.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517298528-1` (2026-12-29-093818-api-live). Every request and reply: [F74/evidence.json](F74/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-33 | en-IN | Pay INR 500 today. | none | Pay five hundred rupees today. | [093226-api-158.wav](../../out/findings/F74/clips/093226-api-158.wav) |
| N-33 | en-IN | Send USD 100 now. | none | Send one hundred U S dollars now | [093226-api-159.wav](../../out/findings/F74/clips/093226-api-159.wav) |
| N-33 | en-IN | It costs $5M to build. | none | It costs fifty lakh US dollars to build. | [093226-api-160.wav](../../out/findings/F74/clips/093226-api-160.wav) |
| N-33 | en-IN | It costs INR1500 now. | none | It costs I N R one five zero zero now | [093226-api-161.wav](../../out/findings/F74/clips/093226-api-161.wav) |
| N-33 | en-IN | The fund has $2bn now. | none | The fund has two US dollars Bn now. | [093226-api-162.wav](../../out/findings/F74/clips/093226-api-162.wav) |
| N-33 | en-IN | Pay US$5 now. | none | Pay E U S five U S dollars now | [093226-api-163.wav](../../out/findings/F74/clips/093226-api-163.wav) |
| N-37 | en-IN | The fund has $3bn now. | none | The fund has three US dollars B N now. | [093818-api-198.wav](../../out/findings/F74/clips/093818-api-198.wav) |
| N-37 | en-IN | It costs US$50 now. | none | It costs US fifty US dollars now. | [093818-api-199.wav](../../out/findings/F74/clips/093818-api-199.wav) |
| N-37 | en-IN | It costs ₹500-₹1000 now. | none | It costs five hundred rupees one thousand rupees now. | [093818-api-200.wav](../../out/findings/F74/clips/093818-api-200.wav) |
| N-37 | en-IN | Pay ₹10-15 lakh now. | none | Pay ten R U P s one five lakh now | [093818-api-201.wav](../../out/findings/F74/clips/093818-api-201.wav) |
| N-37 | en-IN | Rent is ₹8,000-10,000 now. | none | Trent is eight thousand r u p e e s one zero zero zero zero now | [093818-api-202.wav](../../out/findings/F74/clips/093818-api-202.wav) |
| N-37 | en-IN | It costs $2.5bn. | none | It costs two point five US dollars B N | [093818-api-203.wav](../../out/findings/F74/clips/093818-api-203.wav) |

## F75. Re. 1 and 1 st are said as loose letters

**Severity: Medium.** 'Pay Re. 1' is heard as 'P E A R one', '1 st January' as 'one cent january', '2 nd floor' as 'two N D'. English, one voice, one clip each.

Source runs: `skill-1798516946992-1` (2026-12-29-093226-api-live), `skill-1798517298528-1` (2026-12-29-093818-api-live). Every request and reply: [F75/evidence.json](F75/evidence.json). Audio: run `build.py --unpack` first.

| Check | Language | Sent | Dictionary | Heard | Clip |
|---|---|---|---|---|---|
| N-29 | en-IN | Pay Re. 1 only today. | none | P E A R one only today | [093226-api-140.wav](../../out/findings/F75/clips/093226-api-140.wav) |
| N-29 | en-IN | Order: 5 Nos of soap. | none | Order five grains of soap. | [093226-api-141.wav](../../out/findings/F75/clips/093226-api-141.wav) |
| N-29 | en-IN | Father's name: N/A. | none | Father's name N by A | [093226-api-142.wav](../../out/findings/F75/clips/093226-api-142.wav) |
| N-29 | en-IN | New rate w.e.f. 1 January. | none | New rate with effect from first January. | [093226-api-143.wav](../../out/findings/F75/clips/093226-api-143.wav) |
| N-29 | en-IN | Fee: Re 1/- only. | none | Fee re one by only | [093226-api-144.wav](../../out/findings/F75/clips/093226-api-144.wav) |
| N-29 | en-IN | Pay one rupee only today. | none | Pay one rupee only today. | [093226-api-145.wav](../../out/findings/F75/clips/093226-api-145.wav) |
| N-31 | en-IN | Come on 1 st January. | none | Come on one cent january | [093818-api-173.wav](../../out/findings/F75/clips/093818-api-173.wav) |
| N-31 | en-IN | Go to the 2 nd floor. | none | Go to the two N D flow. | [093818-api-174.wav](../../out/findings/F75/clips/093818-api-174.wav) |
| N-31 | en-IN | Go to the 3 rd floor. | none | Go to the three R D flow. | [093818-api-175.wav](../../out/findings/F75/clips/093818-api-175.wav) |
| N-31 | en-IN | He came 4 th today. | none | He came forth today. | [093818-api-176.wav](../../out/findings/F75/clips/093818-api-176.wav) |
| N-31 | en-IN | Meet on 21st and 22nd. | none | Meet on twenty first and twenty second | [093818-api-177.wav](../../out/findings/F75/clips/093818-api-177.wav) |
| N-31 | en-IN | Come on 1st January. | none | Come on first january | [093818-api-178.wav](../../out/findings/F75/clips/093818-api-178.wav) |

## Not confirmed: listen before reporting

- Marathi email `meena.s-24@example.com` was heard garbled (run 2026-12-28-110154-api-live, api-82.wav).
- Hindi and Punjabi `ravi.k_07@okaxis` lost the letter i (same run, api-11.wav and api-91.wav).
- A Hindi voice reading Kannada garbled the word for seven (same run, api-68.wav).
- English `Pay to <UPI ID>` was spelled `P A two` (run 2026-12-28-111143-api-live).

## Held in all 11 languages

mulaw and alaw at 8 kHz, three voices each, longer of two overlapping entries, 100-entry and 10-dictionary limits (English).

Caveat: transcripts are Saaras STT. Listen to a clip before quoting it.
