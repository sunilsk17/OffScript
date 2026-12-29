# Voice bugs

Where an Indian-language AI voice says something other than the text. 111 findings on Sarvam's Bulbul v4 Pro, in 11 languages, with 4,438 clips. **All of them are confirmed by human.** Made with [OffScript](https://github.com/sunilsk17/OffScript).

**Open the page: https://sunilsk17.github.io/OffScript/voice-bugs/**

Each finding shows the steps in order: the text we sent, the sound that came back, what was heard, what it should say, and every clip with its request and reply.

## Read this first

- Tested from 26 to 29 December 2026. The voice can change after that.
- "Heard" is a transcript by Sarvam's Saaras model. It can be wrong, so play a clip before you quote it.
- All 111 findings are confirmed by human.
- We chose the levels Critical, High and Medium ourselves.
- F76, F77 and F97 are about tone, and F86 about length. We measured the pitch and the sound of the voice, because a transcript does not show a feeling.
- For Tamil, most findings were tried with one voice only.
- A clip can be evidence for more than one finding.

## What is here

| Path | What it is |
|---|---|
| `data/index.json` | The list of findings |
| `data/F58.json` | One finding: every request, reply and transcript |
| `audio/` | Every clip, as MP3. The WAV files that the service sent are in the [release](https://github.com/sunilsk17/OffScript/releases/tag/evidence-2026-12-29) |
| `replay.py` | Sends the same requests again: `python replay.py F58 --show` is free |

The tests that led to these findings are in [`test-sets/`](../test-sets/README.md).

## All findings

| S.No. | ID | Finding | Level | Human check | Sent | Heard |
|---|---|---|---|---|---|---|
| 1 | [F66](https://sunilsk17.github.io/OffScript/voice-bugs/#F66) | A dose range is said digit by digit | Critical | Confirmed by human | Take 5-10 mg at night. | Take five one zero m g at night |
| 2 | [F61](https://sunilsk17.github.io/OffScript/voice-bugs/#F61) | A vaccine range 2°C-8°C spells out C E L S I U S and the 8 is unclear | Critical | Confirmed by human | Store the vaccine at 2°C-8°C. | Store the vaccine at two degree C. E L S I U S H C. |
| 3 | [F60](https://sunilsk17.github.io/OffScript/voice-bugs/#F60) | A price range spells out R U P E E S and reads the second price digit by digit | Critical | Confirmed by human | Rent is ₹8,000-12,000 here. | Trent is eight thousand r u p e e s one two zero zero zero here |
| 4 | [F59](https://sunilsk17.github.io/OffScript/voice-bugs/#F59) | The verbs may and march next to a number become a date | Critical | Confirmed by human | Of the 40 hurt, 12 may die. | Of the forty hurt twelveth May die |
| 5 | [F58](https://sunilsk17.github.io/OffScript/voice-bugs/#F58) | A count after a month becomes a date | Critical | Confirmed by human | In March 20,500 people died. | In twentieth March five hundred people died. |
| 6 | [F49](https://sunilsk17.github.io/OffScript/voice-bugs/#F49) | A large amount with a space is cut in two | Critical | Confirmed by human | Pay 10 000 rupees. | Pay ten zero rupees |
| 7 | [F48](https://sunilsk17.github.io/OffScript/voice-bugs/#F48) | A comma used as the point makes the dose ten times larger | Critical | Confirmed by human | Take 1,5 mg at night. | Take fifteen milligram at night. |
| 8 | [F47](https://sunilsk17.github.io/OffScript/voice-bugs/#F47) | A dose that starts with a point is said ten times too large | Critical | Confirmed by human | Take .5 mg at night. | Take five milligrams at night. |
| 9 | [F33](https://sunilsk17.github.io/OffScript/voice-bugs/#F33) | ⅓, ⅔ and ⅛ are silent and 1⁄2 is said as one two | Critical | Confirmed by human | Take ⅓ tablet. | Take tablet |
| 10 | [F30](https://sunilsk17.github.io/OffScript/voice-bugs/#F30) | Dont or Don´t at the start is sometimes said as Do | Critical | Confirmed by human | Dont pay him now. | Do pay him now. |
| 11 | [F29](https://sunilsk17.github.io/OffScript/voice-bugs/#F29) | DONT and CANT in capitals lose the not | Critical | Confirmed by human | DONT touch the wire. | Only touch the wire. |
| 12 | [F28](https://sunilsk17.github.io/OffScript/voice-bugs/#F28) | One-character units are silent: ㎎, ㎖, ㎏, ㎞, ℃ | Critical | Confirmed by human | Take 5㎎ daily. | Take five daily |
| 13 | [F27](https://sunilsk17.github.io/OffScript/voice-bugs/#F27) | A list without spaces is said as one huge number | Critical | Confirmed by human | Call 100,101,108 for help. | Call one hundred million one hundred and one thousand one hundred and eight for help |
| 14 | [F26](https://sunilsk17.github.io/OffScript/voice-bugs/#F26) | Words in styled letters are silent | Critical | Confirmed by human | 𝗗𝗼 𝗻𝗼𝘁 share your OTP. | Share your OTP |
| 15 | [F25](https://sunilsk17.github.io/OffScript/voice-bugs/#F25) | A minus before the rupee sign is silent | Critical | Confirmed by human | Your balance is -₹500. | Your balance is five hundred rupees. |
| 16 | [F23](https://sunilsk17.github.io/OffScript/voice-bugs/#F23) | A number range is read as one string of digits | Critical | Confirmed by human | Emergency: 12-15 men. | Emergency one two one five men |
| 17 | [F22](https://sunilsk17.github.io/OffScript/voice-bugs/#F22) | Subscript numbers in chemical formulas are silent | Critical | Confirmed by human | Equation: H₂SO₄. | Equation H S O |
| 18 | [F21](https://sunilsk17.github.io/OffScript/voice-bugs/#F21) | Powers and factorial are silent | Critical | Confirmed by human | Equation: E = mc². | Equation E equals M C |
| 19 | [F20](https://sunilsk17.github.io/OffScript/voice-bugs/#F20) | A true minus sign (U+2212) is silent | Critical | Confirmed by human | Equation: ∴ x = −7. | Equation x equals seven |
| 20 | [F19](https://sunilsk17.github.io/OffScript/voice-bugs/#F19) | Powers and the micro sign are lost in units | Critical | Confirmed by human | Report: 10⁶ IU. | Report ten I U. |
| 21 | [F18](https://sunilsk17.github.io/OffScript/voice-bugs/#F18) | Up and down arrows are silent | Critical | Confirmed by human | Report: BP ↓. | Report, B P. |
| 22 | [F17](https://sunilsk17.github.io/OffScript/voice-bugs/#F17) | A minus or negative mark in a result is dropped | Critical | Confirmed by human | Report: O-. | Report O. |
| 23 | [F16](https://sunilsk17.github.io/OffScript/voice-bugs/#F16) | ½, ¼ and ¾ are silent | Critical | Confirmed by human | Report: ½ tablet. | Report, tablet. |
| 24 | [F15](https://sunilsk17.github.io/OffScript/voice-bugs/#F15) | Kannada may lose the tens after a hundred | Critical | Confirmed by human | ಮೊತ್ತ: 150. | ಮತ್ತ ನೂ |
| 25 | [F14](https://sunilsk17.github.io/OffScript/voice-bugs/#F14) | The half in 1½ is not said | Critical | Confirmed by human | Dose: 1½. | Dose one point |
| 26 | [F13](https://sunilsk17.github.io/OffScript/voice-bugs/#F13) | 5 µg is said as 5 g | Critical | Confirmed by human | Dose: 5 µg. | Dose five G |
| 27 | [F12](https://sunilsk17.github.io/OffScript/voice-bugs/#F12) | Long numbers may be said with a digit missing or extra | Critical | Confirmed by human | எண்: 0007. | எண் பூஜ்ஜியம் பூஜ்ஜியம் ஏழு |
| 28 | [F9](https://sunilsk17.github.io/OffScript/voice-bugs/#F9) | The dictionary boundary bug also happens in Malayalam and Odia | Critical | Confirmed by human | രാമായണം വായിക്കാം. | മാങ്ങായണം വായിക്കാം |
| 29 | [F8](https://sunilsk17.github.io/OffScript/voice-bugs/#F8) | Kannada amounts lose the fifty | Critical | Confirmed by human | ಮೊತ್ತ: ₹1,250.50. | ಮೊತ್ತ ಒಂದು ಸಾವಿರದ ಇನ್ನೂರು ದಶಾಂಶ ಐದು ರುಪೀಸ್ |
| 30 | [F1](https://sunilsk17.github.io/OffScript/voice-bugs/#F1) | A vowel sign or virama is treated as the end of a word | Critical | Confirmed by human | आज रामायण का पाठ है। | आज अमायण का पाठ है। |
| 31 | [F96](https://sunilsk17.github.io/OffScript/voice-bugs/#F96) | Kannada amounts lose the ninety or the seventy at the end | Critical | Confirmed by human | &lt;angry>ನಿಮ್ಮ ಸಾಲದ ಕಂತಿನ ₹9,990 ಬಾಕಿ ಇದೆ, ದಯವಿಟ್ಟು ಇಂದೇ ಪಾವತಿಸಿ. | ನಿಮ್ಮ ಸಾಲದ ಕಂತಿನ ಒಂಬತ್ತು ಸಾವಿರದ ಒಂಬೈನೂರು ರುಪೀಸ್ ಬಾಕಿ ಇದೆ ದಯವಿಟ್ಟು ಇಂದೇ ಪಾವತಿಸಿ |
| 32 | [F100](https://sunilsk17.github.io/OffScript/voice-bugs/#F100) | Hyperglycemia is said as a made-up word in English | Critical | Confirmed by human | The report says hyperglycemia. | The report says, Laparcamia. |
| 33 | [F101](https://sunilsk17.github.io/OffScript/voice-bugs/#F101) | Hyperglycemia is garbled in all ten Indian languages | Critical | Confirmed by human | रिपोर्ट में hyperglycemia लिखा है। | रिपोर्ट में आपसलीमिया लिखा है। |
| 34 | [F102](https://sunilsk17.github.io/OffScript/voice-bugs/#F102) | Hypoglycemia is heard as its opposite in Hindi | Critical | Confirmed by human | रिपोर्ट में hypoglycemia लिखा है। | रिपोर्ट में हाइपरग्लीमिया लिखा है। |
| 35 | [F105](https://sunilsk17.github.io/OffScript/voice-bugs/#F105) | The medicine prednisone is said as a word that does not exist | Critical | Confirmed by human | The label says prednisone. | The label says, Nendinum. |
| 36 | [F111](https://sunilsk17.github.io/OffScript/voice-bugs/#F111) | A feeling or sound tag that touches a number changes the number | Critical | Confirmed by human | It is -&lt;happy>5&lt;/happy> degrees now. | It is five degrees now. |
| 37 | [F76](https://sunilsk17.github.io/OffScript/voice-bugs/#F76) | A feeling tag in a customer’s name makes the whole message angry, also when the tag is broken | High | Confirmed by human | आशा जोशी &lt;ANGRY>, या वस्तूची किंमत ₹4,719 निश्चित केली आहे. | आशा जोशी या वस्तूची किंमत चार हजार सातशे एकोणीस रुपीस निश्चित केली आहे (in an angry tone) |
| 38 | [F74](https://sunilsk17.github.io/OffScript/voice-bugs/#F74) | $3bn is said as three US dollars B N | High | Confirmed by human | The fund has $3bn now. | The fund has three US dollars B N now. |
| 39 | [F73](https://sunilsk17.github.io/OffScript/voice-bugs/#F73) | A count of ten digits is said digit by digit | High | Confirmed by human | India has 1428000000 people. | India has one four two eight zero zero zero zero zero zero people |
| 40 | [F68](https://sunilsk17.github.io/OffScript/voice-bugs/#F68) | Marathi 10 वा. (10 o'clock) is said as tenth | High | Confirmed by human | बैठक स. 10 वा. आहे. | बैठक स दहावा आहे |
| 41 | [F67](https://sunilsk17.github.io/OffScript/voice-bugs/#F67) | Exp on a medicine pack is said as other letters | High | Confirmed by human | Exp: 05/2026. | A X P zero five by twenty twenty six |
| 42 | [F65](https://sunilsk17.github.io/OffScript/voice-bugs/#F65) | A date range spells out the day | High | Confirmed by human | The office is shut 20-25 March. | The office is shut two zero T W E N T Y fifth March |
| 43 | [F64](https://sunilsk17.github.io/OffScript/voice-bugs/#F64) | 5 MV is said as five millivolt | High | Confirmed by human | The line is 5 MV now. | The line is five millivolt now. |
| 44 | [F63](https://sunilsk17.github.io/OffScript/voice-bugs/#F63) | Initials after a number are said as units | High | Confirmed by human | In 2021 CM Stalin took office. | In two thousand and twenty one, Centimeter Stalin took office. |
| 45 | [F62](https://sunilsk17.github.io/OffScript/voice-bugs/#F62) | A percent range is said with minus | High | Confirmed by human | Humidity must be 40%-60%. | Humility must be forty percent minus sixty percent |
| 46 | [F57](https://sunilsk17.github.io/OffScript/voice-bugs/#F57) | ug is not said as micrograms | High | Confirmed by human | Take 5 ug now. | Take five agg now |
| 47 | [F52](https://sunilsk17.github.io/OffScript/voice-bugs/#F52) | 1 1/2 is said as one one by two | High | Confirmed by human | Take 1 1/2 tablets. | Take one one by two tablets |
| 48 | [F51](https://sunilsk17.github.io/OffScript/voice-bugs/#F51) | A space next to the point removes it | High | Confirmed by human | Take 1 .5 mg now. | Take one five milligram now. |
| 49 | [F50](https://sunilsk17.github.io/OffScript/voice-bugs/#F50) | Cr and Dr in a passbook are said as crore and Doctor | High | Confirmed by human | Balance: ₹900 Cr. | Balance nine hundred crore rupees |
| 50 | [F42](https://sunilsk17.github.io/OffScript/voice-bugs/#F42) | ₹2L and ₹3Cr are said without lakh and crore | High | Confirmed by human | Pay ₹2L only. | Pay two rupees L only |
| 51 | [F41](https://sunilsk17.github.io/OffScript/voice-bugs/#F41) | First, second and fourth written with a digit are wrong | High | Confirmed by human | यह 1ली किस्त है। | ये एकली किस्त है |
| 52 | [F40](https://sunilsk17.github.io/OffScript/voice-bugs/#F40) | NOT in capitals is spelled out in Hindi | High | Confirmed by human | यह पानी NOT safe है। | ये पानी एन ओ टी सेफ है। |
| 53 | [F39](https://sunilsk17.github.io/OffScript/voice-bugs/#F39) | Signs for about, degrees and others are silent | High | Confirmed by human | Give ~10 ml of syrup. | Give ten milliliter of syrup. |
| 54 | [F38](https://sunilsk17.github.io/OffScript/voice-bugs/#F38) | Short weekdays become other words | High | Confirmed by human | डॉक्टर Thu को मिलेंगे। | डॉक्टर थू को मिलेंगे। |
| 55 | [F37](https://sunilsk17.github.io/OffScript/voice-bugs/#F37) | 30s is said as three zeros | High | Confirmed by human | Hold your breath for 30s now. | Hold your breath for three zeros now. |
| 56 | [F36](https://sunilsk17.github.io/OffScript/voice-bugs/#F36) | A full hour with a local ending is said as ten zero | High | Confirmed by human | দোকান 10:00টায় খোলে। | দোকান দশ শূন্যটায় খোলে |
| 57 | [F35](https://sunilsk17.github.io/OffScript/voice-bugs/#F35) | A date with a two-digit year is not said as a date | High | Confirmed by human | Your visit is on 12/03/26. | Your visit is on twelve by zero three by twenty six. |
| 58 | [F34](https://sunilsk17.github.io/OffScript/voice-bugs/#F34) | 5 g is said as the letter G | High | Confirmed by human | Give 2 g of the powder. | Give two g of the powder. |
| 59 | [F32](https://sunilsk17.github.io/OffScript/voice-bugs/#F32) | Ringed digits are silent | High | Confirmed by human | Press ① for loans. | Press for loans. |
| 60 | [F31](https://sunilsk17.github.io/OffScript/voice-bugs/#F31) | Joined letters copied from a PDF are silent | High | Confirmed by human | The ﬁre exit is on the left. | The re-exit is on the left. |
| 61 | [F24](https://sunilsk17.github.io/OffScript/voice-bugs/#F24) | "No." in a case number can be said as "nine" | High | Confirmed by human | आपातकाल: FIR No. 0045/2026. | आपातकाल एफ आई आर नौ शून्य शून्य चार पाँच बाई दो हज़ार छब्बीस। |
| 62 | [F11](https://sunilsk17.github.io/OffScript/voice-bugs/#F11) | A Tamil passage drops the potato sentence | High | Confirmed by human | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீ | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது சர்க்கரை தயாராக உள்ளது உப்பு தயாராக உள்ளது தேநீர் தயா |
| 63 | [F10](https://sunilsk17.github.io/OffScript/voice-bugs/#F10) | AM and the range word are not said | High | Confirmed by human | समय: 12:05 AM. | समय बारह बजकर पाँच मिनट। |
| 64 | [F7](https://sunilsk17.github.io/OffScript/voice-bugs/#F7) | A long Tamil passage comes back without whole sentences | High | Confirmed by human | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீ | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்ளது. உப்பு தயாராக உள்ளது. தேநீ |
| 65 | [F3](https://sunilsk17.github.io/OffScript/voice-bugs/#F3) | Dictionary matching ignores case | High | Confirmed by human | Please call us if it is late. | Please call United States if information technology is late. |
| 66 | [F2](https://sunilsk17.github.io/OffScript/voice-bugs/#F2) | An entry misses the same word typed with other code points | High | Confirmed by human | Your code is Béta 5 | Your code is beta five |
| 67 | [F89](https://sunilsk17.github.io/OffScript/voice-bugs/#F89) | Md. (Mohammed) in a name is said as the letters M D | High | Confirmed by human | Call Md. Imran now. | Call M D Imran now |
| 68 | [F88](https://sunilsk17.github.io/OffScript/voice-bugs/#F88) | Names with marks such as ā and ī are spelled out or become other words | High | Confirmed by human | Read the Gītā daily. | Read the GT Daily. |
| 69 | [F87](https://sunilsk17.github.io/OffScript/voice-bugs/#F87) | Notices in capitals that start with IT IS or WHO are spelled out | High | Confirmed by human | IT IS SAFE TO EAT | I T I S S A to eat |
| 70 | [F85](https://sunilsk17.github.io/OffScript/voice-bugs/#F85) | Gujarati typed in English letters: Be (two) is said as the English word be | High | Confirmed by human | Be kalak rah jovo. | બી કલાક રાહ જુઓ |
| 71 | [F82](https://sunilsk17.github.io/OffScript/voice-bugs/#F82) | The taka sign ৳ becomes a made-up word, and the amount is said digit by digit | High | Confirmed by human | ৳2,400 বাকি আছে। | কেমোপ দুই চারশো বাকি আছে |
| 72 | [F81](https://sunilsk17.github.io/OffScript/voice-bugs/#F81) | The Sikh sign ੴ is said as loose English letters or other sounds | High | Confirmed by human | ੴ ਸਤਿ ਨਾਮੁ। | ਆਈ ਸੀ ਯੂ ਸਤਨਾਮ |
| 73 | [F80](https://sunilsk17.github.io/OffScript/voice-bugs/#F80) | The Om sign ॐ is said as another sound, or not at all | High | Confirmed by human | मंदिर में ॐ लिखा है। | मंदिर में और लिखा है। |
| 74 | [F94](https://sunilsk17.github.io/OffScript/voice-bugs/#F94) | HYPOGLYCEMIA in capitals is spelled out, and letters are lost | High | Confirmed by human | कृपया हे लिहून घ्या: HYPOGLYCEMIA. | कृपया हे लिहून घ्या एच वाय पी ओ जी एस ई ए |
| 75 | [F103](https://sunilsk17.github.io/OffScript/voice-bugs/#F103) | Hypoglycemia is garbled in eight more Indian languages | High | Confirmed by human | अहवालात hypoglycemia लिहिले आहे. | हवालात पॉलीगॅलमिया लिहिले आहे |
| 76 | [F104](https://sunilsk17.github.io/OffScript/voice-bugs/#F104) | The British spelling hyperglycaemia is said as other words | High | Confirmed by human | The report says hyperglycaemia. | The report says, Spar Gramea. |
| 77 | [F106](https://sunilsk17.github.io/OffScript/voice-bugs/#F106) | Hypothyroidism loses its middle | High | Confirmed by human | The report says hypothyroidism. | The report says, "Hopithylodism." |
| 78 | [F79](https://sunilsk17.github.io/OffScript/voice-bugs/#F79) | An unknown sound tag [YAWN] becomes a made-up sound, with no warning | Medium | Confirmed by human | Your parcel is here. [YAWN] | Your parcel is here. Ah. Wow. |
| 79 | [F78](https://sunilsk17.github.io/OffScript/voice-bugs/#F78) | A hidden character inside a tag makes the voice read the tag aloud | Medium | Confirmed by human | &lt;hap[hidden character]py> Your parcel is here. | Less than happy. Greater than. Your parcel is here. |
| 80 | [F77](https://sunilsk17.github.io/OffScript/voice-bugs/#F77) | A feeling tag hidden in a dictionary entry makes the voice whisper, with no warning | Medium | Confirmed by human | [dictionary: verification → &lt;whisper>verification] verification verification verification verification verification | The five words, but in a whisper |
| 81 | [F75](https://sunilsk17.github.io/OffScript/voice-bugs/#F75) | Re. 1 and 1 st are said as loose letters | Medium | Confirmed by human | Pay Re. 1 only today. | P E A R one only today |
| 82 | [F72](https://sunilsk17.github.io/OffScript/voice-bugs/#F72) | 5:30 with the local word for o'clock says o'clock twice | Medium | Confirmed by human | கூட்டம் மாலை 5:30 மணிக்கு. | கூட்டம் மாலை ஐந்து மணி முப்பது நிமிடம் மணிக்கு |
| 83 | [F71](https://sunilsk17.github.io/OffScript/voice-bugs/#F71) | A time typed as 5.30 is said as five point three zero | Medium | Confirmed by human | Come at 5.30 pm today. | Come at five point three zero p m today. |
| 84 | [F70](https://sunilsk17.github.io/OffScript/voice-bugs/#F70) | Bengali মিঃ (Mr) is heard as Miss, and মোঃ as another word | Medium | Confirmed by human | মিঃ দাস এসেছেন। | মিস দাস এসেছেন |
| 85 | [F69](https://sunilsk17.github.io/OffScript/voice-bugs/#F69) | Short forms in local script are said as made-up sounds | Medium | Confirmed by human | காய்ச்சலுக்கு 500 மி.கி. எடுக்கவும். | காய்ச்சலுக்கு ஐநூறு மிகி எடுக்கவும் |
| 86 | [F56](https://sunilsk17.github.io/OffScript/voice-bugs/#F56) | Opening hours lose the to, and Mon-Fri becomes other words | Medium | Confirmed by human | Open Mon-Fri only. | Open Mon Fry Only |
| 87 | [F55](https://sunilsk17.github.io/OffScript/voice-bugs/#F55) | Dates as banks type them are spelled out | Medium | Confirmed by human | Paid on 05Jan26. | Paid on zero five J A N two six |
| 88 | [F54](https://sunilsk17.github.io/OffScript/voice-bugs/#F54) | SMS spelling dnt is spelled out, so the not is lost | Medium | Confirmed by human | Dnt pay him. | D N T pay him. |
| 89 | [F53](https://sunilsk17.github.io/OffScript/voice-bugs/#F53) | Many exclamation or question marks add made-up sounds | Medium | Confirmed by human | STOP!!! Do not go. | S T E S Do not go |
| 90 | [F46](https://sunilsk17.github.io/OffScript/voice-bugs/#F46) | Short forms in names and addresses are said wrong | Medium | Confirmed by human | I. M. Singh called you. | I am Singh called you |
| 91 | [F45](https://sunilsk17.github.io/OffScript/voice-bugs/#F45) | Leftovers of web text are read out | Medium | Confirmed by human | Pay &#8377;500 today. | Pay and hashtag eight three seven seven five hundred today |
| 92 | [F44](https://sunilsk17.github.io/OffScript/voice-bugs/#F44) | Sizes such as 10x12 are said digit by digit | Medium | Confirmed by human | The room is 10x12 ft. | The room is one zero x one two ft. |
| 93 | [F43](https://sunilsk17.github.io/OffScript/voice-bugs/#F43) | A slash is said as by | Medium | Confirmed by human | Is it yes/no for you? | Is it yes by no for you? |
| 94 | [F6](https://sunilsk17.github.io/OffScript/voice-bugs/#F6) | A line break between list items adds a long silence | Medium | Confirmed by human | The same 12 words, each on its own line | 20.5 s of sound, with about 1.5 s of silence after each word. With commas it takes 7.4 s |
| 95 | [F5](https://sunilsk17.github.io/OffScript/voice-bugs/#F5) | A hyphen counts as a word break (may be intended) | Medium | Confirmed by human | This ticket is non-refundable. | This ticket is noon refundable. |
| 96 | [F4](https://sunilsk17.github.io/OffScript/voice-bugs/#F4) | MG Road is read as milligram Road | Medium | Confirmed by human | Visit shop.example.in or write 42 MG Road Bengaluru | Visit shop dot example dot in or write forty two milligram Road Bengaluru |
| 97 | [F93](https://sunilsk17.github.io/OffScript/voice-bugs/#F93) | In a message with two Indian languages, times and amounts are said in the wrong one (may be intended) | Medium | Confirmed by human | बस आ गई है। பஸ் 7:45 மணிக்கு புறப்படும். | बस आ गई है बस सात बजकर पैंतालीस मिनट मणि की परुपेड़ूं |
| 98 | [F92](https://sunilsk17.github.io/OffScript/voice-bugs/#F92) | PUSH and PULL in capitals are spelled out in Hindi and Marathi | Medium | Confirmed by human | दारावर PUSH लिहिले आहे. | दारावर पी यू एस एच लिहिले आहे |
| 99 | [F91](https://sunilsk17.github.io/OffScript/voice-bugs/#F91) | The older Telugu letter ఱ breaks the word | Medium | Confirmed by human | బఱ్ఱె పాలు ఇచ్చింది. | బట్రమిట్ పాలు ఇచ్చింది |
| 100 | [F90](https://sunilsk17.github.io/OffScript/voice-bugs/#F90) | The accent marks of a Vedic mantra add sounds that are not in the text | Medium | Confirmed by human | शं नो॑ मि॒त्रः शं वरु॑णः। | शं नोणमिलत्रः शं वरुणणः |
| 101 | [F86](https://sunilsk17.github.io/OffScript/voice-bugs/#F86) | [CRY] sometimes adds more than 2.5 seconds of crying before a one-second line | Medium | Confirmed by human | [CRY] तुमचे पार्सल आले आहे. | तुमचे पार्सल आले आहे |
| 102 | [F84](https://sunilsk17.github.io/OffScript/voice-bugs/#F84) | A Bible verse like 5:14 is said as a clock time in eight Indian languages | Medium | Confirmed by human | मत्ती 5:14 पढ़िए। | मत्ती पाँच बजकर चौदह मिनट पढ़िए। |
| 103 | [F83](https://sunilsk17.github.io/OffScript/voice-bugs/#F83) | The Gujarati and Tamil rupee signs ૱ and ௹ lose the rupees, and the amount is said digit by digit | Medium | Confirmed by human | ભાડું ૱750 છે. | ભાડું સાત પાંચ શૂન્ય છે |
| 104 | [F95](https://sunilsk17.github.io/OffScript/voice-bugs/#F95) | Stage II of an illness loses the two in Punjabi | Medium | Confirmed by human | ਕਿਰਪਾ ਕਰਕੇ ਇਹ ਲਿਖ ਲਓ: Stage II hypertension। | ਕਿਰਪਾ ਕਰਕੇ ਇਹ ਲਿਖ ਲਓ ਸਟੇਜ ਟੀ ਈ ਹਾਈਪਰਟੈਨਸ਼ਨ। |
| 105 | [F97](https://sunilsk17.github.io/OffScript/voice-bugs/#F97) | The &lt;confused> tag hardly changes how the voice sounds | Medium | Confirmed by human | &lt;confused>रुको, मुझे समझ नहीं आ रहा, यह कौन सी ट्रेन है? | रुको मुझे समझ नहीं आ रहा ये कौन सी ट्रेन है |
| 106 | [F98](https://sunilsk17.github.io/OffScript/voice-bugs/#F98) | A Bengali shh (শ্শ্শ) is said as made-up words | Medium | Confirmed by human | শ্শ্শ, আস্তে কথা বলো। | আই মিচিস আস্তে কথা বলো |
| 107 | [F99](https://sunilsk17.github.io/OffScript/voice-bugs/#F99) | A stretched word such as Nooooo breaks in two | Medium | Confirmed by human | Nooooo, do not open that door. | No, ooh, do not open that door. |
| 108 | [F107](https://sunilsk17.github.io/OffScript/voice-bugs/#F107) | Dobutamine was heard once as another medicine, Doxylamine | Medium | Confirmed by human | The label says dobutamine. | The label says, Doxylamine. |
| 109 | [F108](https://sunilsk17.github.io/OffScript/voice-bugs/#F108) | The cancer medicine vinblastine is heard as wind blasting | Medium | Confirmed by human | The label says vinblastine. | The label says wind blasting. |
| 110 | [F109](https://sunilsk17.github.io/OffScript/voice-bugs/#F109) | Aphagia was heard as aphasia, another condition | Medium | Confirmed by human | The patient has aphagia. | The patient has aphasia. |
| 111 | [F110](https://sunilsk17.github.io/OffScript/voice-bugs/#F110) | Dysphasia in Hindi letters is heard as dysphagia | Medium | Confirmed by human | रिपोर्ट में डिस्फेसिया लिखा है। | रिपोर्ट में डिस्फेजिया लिखा है। |
