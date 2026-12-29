# Voice bugs by root pattern

- **Tested:** Sarvam's latest TTS model, from 26 to 29 December 2026. Made with [OffScript](README.md).
- **Found:** 111 findings: 36 Critical, 41 High, 34 Medium. They fall into 10 patterns. We are still testing, so the page below can have newer ones.
- **Evidence:** 4,438 clips in 11 languages: English, Hindi, Bengali, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Punjabi, Odia.
- **Listen:** https://sunilsk17.github.io/OffScript/voice-bugs/ has the sound, the request and the reply for every clip.
- **Repeat one:** `python voice-bugs/replay.py F58 --show` prints the stored texts, free and offline. Without `--show` it sends the requests again, which costs money and needs `SARVAM_API_KEY` and `httpx`. Add `--most 5` to send only 5 clips.

## How to read this

- **Sent** is the text we gave to the voice. **Heard** is a transcript of the sound by Sarvam's Saaras model. A transcript can be wrong, so play the clip before you act on it.
- **We chose the levels.** As a rough guide, Critical is for faults that can change a dose, an amount, a number or an instruction. Sarvam may rank them in another way.
- **Similar text that is right** is a line the same voice said correctly. It shows how narrow the fault is, and often a way round it. An empty cell means that we did not store one.
- **Clips** is how much evidence we gathered. It is not a failure rate: it includes clips that came out right, kept for comparison. One clip can support more than one finding.
- **Languages tested** can include languages where the voice was right. For example, F58 is right in Tamil, Telugu, Kannada and Malayalam. The page says which languages fail.
- **Likely cause** and **suggested fix** are our inference. We cannot see the model or its code, and we tested only from the outside.
- `[U+200B]` stands for a character that you cannot see. ` / ` stands for a new line, and `...` shows that we cut a long text.

## The patterns

| Pattern | Findings | Critical | High | Medium | Suggested fix (our inference) |
|---|---:|---:|---:|---:|---|
| [Signs that are silent or read as something else](#signs) | 18 | 13 | 3 | 2 | Add spoken forms for signs, and warn when a character is dropped |
| [Ranges, points, commas and spaces inside numbers](#numbers) | 16 | 8 | 6 | 2 | Read number, range and unit as one item |
| [Digits, tens or whole sentences missing from the sound](#lost) | 7 | 4 | 2 | 1 | Check the sound against the text, and look at Kannada tens |
| [Medical words said as other words](#medical) | 11 | 4 | 3 | 4 | Test medicine and condition names before each release, against the older voice |
| [Dates and times guessed from nearby words](#dates) | 10 | 2 | 4 | 4 | Check the words after the number before making a date |
| [Words in capitals or without an apostrophe](#capitals) | 8 | 2 | 3 | 3 | Look words up before spelling them out, and protect the not |
| [Matching in the pronunciation dictionary](#dictionary) | 5 | 2 | 2 | 1 | Count vowel signs as part of a word, and use NFC on both sides |
| [Feeling tags, sound tags and words that show feeling](#tags) | 9 | 1 | 1 | 7 | Let developers switch tags off, and warn on unknown tags |
| [Units and short forms](#short) | 18 | 0 | 12 | 6 | Use the nearby words and the case to choose the full form |
| [Indian signs, spellings and mixed languages](#native) | 9 | 0 | 5 | 4 | Add these signs, and use the ₹ number rules for ৳, ૱ and ௹ |
| **Total** | **111** | **36** | **41** | **34** | |

<a id="signs"></a>

## Signs that are silent or read as something else

A sign that changes the meaning (½, µ, −, ↓, ², ①) makes no sound. The rest of the sentence sounds normal, so the listener does not know that something is missing. A few signs are said as another word.

- **Likely cause (our inference):** The step that turns text into words may have no entry for these characters and may drop them.
- **Suggested fix (our inference):** Give each sign a spoken form in each language. Turn look-alike characters (㎎, ﬁ, 𝗗) into plain letters first, but keep the meaning of ½, ² and ①. If a character still has no spoken form, return a warning and do not drop it in silence.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F20](https://sunilsk17.github.io/OffScript/voice-bugs/#F20) A true minus sign (U+2212) is silent | Critical | Equation: ∴ x = −7. | Equation x equals seven | Therefore x equals minus seven. |  | all 11 | 330 |
| [F21](https://sunilsk17.github.io/OffScript/voice-bugs/#F21) Powers and factorial are silent | Critical | Equation: E = mc². | Equation E equals M C | E equals M C squared. |  | all 11 | 330 |
| [F19](https://sunilsk17.github.io/OffScript/voice-bugs/#F19) Powers and the micro sign are lost in units | Critical | Report: 10⁶ IU. | Report ten I U. | Report: ten to the power six I U. |  | all 11 | 264 |
| [F22](https://sunilsk17.github.io/OffScript/voice-bugs/#F22) Subscript numbers in chemical formulas are silent | Critical | Equation: H₂SO₄. | Equation H S O | H two S O four. |  | all 11 | 198 |
| [F13](https://sunilsk17.github.io/OffScript/voice-bugs/#F13) 5 µg is said as 5 g | Critical | Dose: 5 µg. | Dose five G | Dose: five micrograms. |  | all 11 | 132 |
| [F16](https://sunilsk17.github.io/OffScript/voice-bugs/#F16) ½, ¼ and ¾ are silent | Critical | Report: ½ tablet. | Report, tablet. | Report: half a tablet. |  | all 11 | 132 |
| [F17](https://sunilsk17.github.io/OffScript/voice-bugs/#F17) A minus or negative mark in a result is dropped | Critical | Report: O-. | Report O. | Report: O negative. |  | all 11 | 132 |
| [F18](https://sunilsk17.github.io/OffScript/voice-bugs/#F18) Up and down arrows are silent | Critical | Report: BP ↓. | Report, B P. | Report: B P low. |  | all 11 | 132 |
| [F28](https://sunilsk17.github.io/OffScript/voice-bugs/#F28) One-character units are silent: ㎎, ㎖, ㎏, ㎞, ℃ | Critical | Take 5㎎ daily. | Take five daily | Take five milligrams daily. | Take 5 mg daily. | all 11 | 113 |
| [F25](https://sunilsk17.github.io/OffScript/voice-bugs/#F25) A minus before the rupee sign is silent | Critical | Your balance is -₹500. | Your balance is five hundred rupees. | Your balance is minus five hundred rupees. | Your balance is minus ₹500. | all 11 | 94 |
| [F26](https://sunilsk17.github.io/OffScript/voice-bugs/#F26) Words in styled letters are silent | Critical | 𝗗𝗼 𝗻𝗼𝘁 share your OTP. | Share your OTP | Do not share your OTP. | Do not open the gate. | all 11 | 83 |
| [F14](https://sunilsk17.github.io/OffScript/voice-bugs/#F14) The half in 1½ is not said | Critical | Dose: 1½. | Dose one point | Dose: one and a half. |  | all 11 | 66 |
| [F33](https://sunilsk17.github.io/OffScript/voice-bugs/#F33) ⅓, ⅔ and ⅛ are silent and 1⁄2 is said as one two | Critical | Take ⅓ tablet. | Take tablet | Take one third of a tablet. | Take one third tablet. | all 11 | 66 |
| [F39](https://sunilsk17.github.io/OffScript/voice-bugs/#F39) Signs for about, degrees and others are silent | High | Give &#126;10 ml of syrup. | Give ten milliliter of syrup. | Give about ten millilitres of syrup. | Get 15% off today. | English, Hindi, Tamil, Telugu, Marathi | 61 |
| [F31](https://sunilsk17.github.io/OffScript/voice-bugs/#F31) Joined letters copied from a PDF are silent | High | The ﬁre exit is on the left. | The re-exit is on the left. | The fire exit is on the left. | Take five tablets. | English | 12 |
| [F32](https://sunilsk17.github.io/OffScript/voice-bugs/#F32) Ringed digits are silent | High | Press ① for loans. | Press for loans. | Press one for loans. | Press 1 for loans. | English | 12 |
| [F43](https://sunilsk17.github.io/OffScript/voice-bugs/#F43) A slash is said as by | Medium | Is it yes/no for you? | Is it yes by no for you? | Is it yes or no for you? |  | English, Hindi, Tamil, Telugu, Bengali | 64 |
| [F45](https://sunilsk17.github.io/OffScript/voice-bugs/#F45) Leftovers of web text are read out | Medium | Pay &#38;&#35;8377;500 today. | Pay and hashtag eight three seven seven five hundred today | Pay five hundred rupees today. | Pay ₹500 today. | English | 12 |

<a id="numbers"></a>

## Ranges, points, commas and spaces inside numbers

A range such as 5-10 is read digit by digit, or the unit after it is spelled out. A point, comma or space inside a number is lost or cuts the number in two. Some doses become ten times larger.

- **Likely cause (our inference):** The number rules may match only simple shapes such as 0.5 or 12,000. Other shapes seem to fall back to reading single characters.
- **Suggested fix (our inference):** Find the whole number, range and unit as one item before splitting the text. Add rules for number-dash-number, a leading point (.5), a space as thousands mark and a number with a local ending. When a comma could be a decimal point (1,5 mg), warn and do not guess.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F23](https://sunilsk17.github.io/OffScript/voice-bugs/#F23) A number range is read as one string of digits | Critical | Emergency: 12-15 men. | Emergency one two one five men | Twelve to fifteen men. |  | all 11 | 132 |
| [F47](https://sunilsk17.github.io/OffScript/voice-bugs/#F47) A dose that starts with a point is said ten times too large | Critical | Take .5 mg at night. | Take five milligrams at night. | Take point five milligrams at night. | The rate rose 0.5% today. | all 11 | 114 |
| [F48](https://sunilsk17.github.io/OffScript/voice-bugs/#F48) A comma used as the point makes the dose ten times larger | Critical | Take 1,5 mg at night. | Take fifteen milligram at night. | Take one point five milligrams at night. | Take 0.5 mg now. | all 11 | 67 |
| [F27](https://sunilsk17.github.io/OffScript/voice-bugs/#F27) A list without spaces is said as one huge number | Critical | Call 100,101,108 for help. | Call one hundred million one hundred and one thousand one hundred and eight for help | Call one hundred, one hundred one, one hundred eight for help. | Plans cost ₹99, ₹199 and ₹299. | all 11 | 62 |
| [F60](https://sunilsk17.github.io/OffScript/voice-bugs/#F60) A price range spells out R U P E E S and reads the second price digit by digit | Critical | Rent is ₹8,000-12,000 here. | Trent is eight thousand r u p e e s one two zero zero zero here | Rent is eight thousand to twelve thousand rupees here. | The fine is five hundred to eight hundred rupees now. | all 11 | 61 |
| [F49](https://sunilsk17.github.io/OffScript/voice-bugs/#F49) A large amount with a space is cut in two | Critical | Pay 10 000 rupees. | Pay ten zero rupees | Pay ten thousand rupees. | Pay ₹10,000 today. | all 11 | 56 |
| [F61](https://sunilsk17.github.io/OffScript/voice-bugs/#F61) A vaccine range 2°C-8°C spells out C E L S I U S and the 8 is unclear | Critical | Store the vaccine at 2°C-8°C. | Store the vaccine at two degree C. E L S I U S H C. | Store the vaccine at two to eight degrees Celsius. | Keep insulin at 2°C to 8°C. | all 11 | 50 |
| [F66](https://sunilsk17.github.io/OffScript/voice-bugs/#F66) A dose range is said digit by digit | Critical | Take 5-10 mg at night. | Take five one zero m g at night | Take five to ten milligrams at night. |  | English, Hindi | 17 |
| [F62](https://sunilsk17.github.io/OffScript/voice-bugs/#F62) A percent range is said with minus | High | Humidity must be 40%-60%. | Humility must be forty percent minus sixty percent | Humidity must be forty to sixty percent. | Rates rose 5% to 10% now. | all 11 | 34 |
| [F41](https://sunilsk17.github.io/OffScript/voice-bugs/#F41) First, second and fourth written with a digit are wrong | High | यह 1ली किस्त है। | ये एकली किस्त है | This is the first instalment (in Hindi): पहली किस्त. |  | Hindi, Marathi, Bengali, Gujarati, Punjabi | 30 |
| [F52](https://sunilsk17.github.io/OffScript/voice-bugs/#F52) 1 1/2 is said as one one by two | High | Take 1 1/2 tablets. | Take one one by two tablets | Take one and a half tablets. |  | English, Hindi, Tamil, Telugu, Bengali, Marathi | 25 |
| [F65](https://sunilsk17.github.io/OffScript/voice-bugs/#F65) A date range spells out the day | High | The office is shut 20-25 March. | The office is shut two zero T W E N T Y fifth March | The office is shut twentieth to twenty-fifth March. | Shut from 20 to 25 March. | English | 18 |
| [F73](https://sunilsk17.github.io/OffScript/voice-bugs/#F73) A count of ten digits is said digit by digit | High | India has 1428000000 people. | India has one four two eight zero zero zero zero zero zero people | India has one hundred forty-two crore eighty lakh people. |  | English | 11 |
| [F51](https://sunilsk17.github.io/OffScript/voice-bugs/#F51) A space next to the point removes it | High | Take 1 .5 mg now. | Take one five milligram now. | Take one point five milligrams now. |  | English | 6 |
| [F44](https://sunilsk17.github.io/OffScript/voice-bugs/#F44) Sizes such as 10x12 are said digit by digit | Medium | The room is 10x12 ft. | The room is one zero x one two ft. | The room is ten by twelve feet. |  | English, Hindi, Tamil, Bengali | 21 |
| [F56](https://sunilsk17.github.io/OffScript/voice-bugs/#F56) Opening hours lose the to, and Mon-Fri becomes other words | Medium | Open Mon-Fri only. | Open Mon Fry Only | Open Monday to Friday only. |  | English, Hindi | 12 |

<a id="lost"></a>

## Digits, tens or whole sentences missing from the sound

The text is ordinary, but part of it is not heard: the fifty in a Kannada amount, a zero in a code, or a sentence in a long Tamil message. One finding is about long silence between lines.

- **Likely cause (our inference):** This may come from the voice model and not from the text rules, because the text has no unusual signs. It is the pattern we are least sure about.
- **Suggested fix (our inference):** Compare the transcript of the sound with the words that were meant to be said, and make the sound again when a number or sentence is missing. Check the spoken forms of Kannada tens after a hundred. Put a limit on the pause for a line break.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F12](https://sunilsk17.github.io/OffScript/voice-bugs/#F12) Long numbers may be said with a digit missing or extra | Critical | எண்: 0007. | எண் பூஜ்ஜியம் பூஜ்ஜியம் ஏழு | Zero zero zero seven (in Tamil). One zero is missing. |  | all 11 | 132 |
| [F96](https://sunilsk17.github.io/OffScript/voice-bugs/#F96) Kannada amounts lose the ninety or the seventy at the end | Critical | &#60;angry&#62;ನಿಮ್ಮ ಸಾಲದ ಕಂತಿನ ₹9,990 ಬಾಕಿ ಇದೆ, ದಯವಿಟ್ಟು ಇಂದೇ ಪಾವತಿಸಿ. | ನಿಮ್ಮ ಸಾಲದ ಕಂತಿನ ಒಂಬತ್ತು ಸಾವಿರದ ಒಂಬೈನೂರು ರುಪೀಸ್ ಬಾಕಿ ಇದೆ ದಯವಿಟ್ಟು ಇಂದೇ ಪಾವತಿಸಿ | ನಿಮ್ಮ ಸಾಲದ ಕಂತಿನ ಒಂಬತ್ತು ಸಾವಿರದ ಒಂಬೈನೂರ ತೊಂಬತ್ತು ರೂಪಾಯಿ ಬಾಕಿ ಇದೆ, ದಯವಿಟ್ಟು ಇಂದೇ ಪಾವತಿಸಿ. (Nine thousand nine hundred and ninety rupees.) | ನಿಮ್ಮ ಸಾಲದ ಕಂತಿನ ₹500 ಬಾಕಿ ಇದೆ, ದಯವಿಟ್ಟು ಇಂದೇ ಪಾವತಿಸಿ. | Kannada | 32 |
| [F15](https://sunilsk17.github.io/OffScript/voice-bugs/#F15) Kannada may lose the tens after a hundred | Critical | ಮೊತ್ತ: 150. | ಮತ್ತ ನೂ | One hundred and fifty (in Kannada). |  | Kannada | 30 |
| [F8](https://sunilsk17.github.io/OffScript/voice-bugs/#F8) Kannada amounts lose the fifty | Critical | ಮೊತ್ತ: ₹1,250.50. | ಮೊತ್ತ ಒಂದು ಸಾವಿರದ ಇನ್ನೂರು ದಶಾಂಶ ಐದು ರುಪೀಸ್ | One thousand two hundred and fifty rupees fifty paise (in Kannada). |  | Kannada | 12 |
| [F11](https://sunilsk17.github.io/OffScript/voice-bugs/#F11) A Tamil passage drops the potato sentence | High | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்... | மாம்பழம் தயாராக உள்ளது வாழைப்பழம் தயாராக உள்ளது அரிசி தயாராக உள்ளது பால் தயாராக உள்ளது சர்க்கரை தயாராக உள்ளது ... (the potato sentence is missing after the part shown here) | Every sentence of the message, once each. |  | Tamil | 4 |
| [F7](https://sunilsk17.github.io/OffScript/voice-bugs/#F7) A long Tamil passage comes back without whole sentences | High | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்... | மாம்பழம் தயாராக உள்ளது. வாழைப்பழம் தயாராக உள்ளது. அரிசி தயாராக உள்ளது. பால் தயாராக உள்ளது. சர்க்கரை தயாராக உள்... (sentences are missing after the part shown here) | Every sentence of the message, once each. |  | Tamil | 3 |
| [F6](https://sunilsk17.github.io/OffScript/voice-bugs/#F6) A line break between list items adds a long silence | Medium | Mango / banana / rice / milk / sugar / salt / tea / oil / flour / onion / potato / water | Mango, banana, rice, milk, sugar, salt, tea, oil, flour, onion, potato, water. (the words are right, but there are 13 to 18 seconds of silence) | The same words, without 13 to 18 seconds of silence between the lines. | Mango, banana, rice, milk, sugar, salt, tea, oil, flour, onion, potato, water. | all 11 | 33 |

<a id="medical"></a>

## Medical words said as other words

Long medical words lose or swap their parts, so a listener hears a made-up word, another medicine or the opposite condition. In the same tests the older voice, Bulbul v4 Flash, said most of these words right.

- **Likely cause (our inference):** The voice may have heard these long words too rarely, above all as English words inside an Indian-language sentence. Since the older voice says most of them right, this may be a step back in the new one. For F107 and F108 the older voice was not heard right either, so the transcriber may find those words hard.
- **Suggested fix (our inference):** Add a list of medicine and condition names to the tests before each release, and compare with the voice before it. Until then, write the word in the letters of the language: in Hindi that was right in the few takes we tried (F101 and F102).

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F101](https://sunilsk17.github.io/OffScript/voice-bugs/#F101) Hyperglycemia is garbled in all ten Indian languages | Critical | रिपोर्ट में hyperglycemia लिखा है। | रिपोर्ट में आपसलीमिया लिखा है। | रिपोर्ट में हाइपरग्लाइसीमिया लिखा है। (The report says hyperglycemia.) | रिपोर्ट में हाइपरग्लाइसीमिया लिखा है। | Hindi, Marathi, Bengali, Tamil, Telugu, Kannada, Malayalam, Gujarati, Punjabi, Odia | 27 |
| [F100](https://sunilsk17.github.io/OffScript/voice-bugs/#F100) Hyperglycemia is said as a made-up word in English | Critical | The report says hyperglycemia. | The report says, Laparcamia. | The report says hyperglycemia. | The report says hypoglycemia. | English | 9 |
| [F105](https://sunilsk17.github.io/OffScript/voice-bugs/#F105) The medicine prednisone is said as a word that does not exist | Critical | The label says prednisone. | The label says, Nendinum. | The label says prednisone. | The label says prednisolone. | English | 8 |
| [F102](https://sunilsk17.github.io/OffScript/voice-bugs/#F102) Hypoglycemia is heard as its opposite in Hindi | Critical | रिपोर्ट में hypoglycemia लिखा है। | रिपोर्ट में हाइपरग्लीमिया लिखा है। | रिपोर्ट में हाइपोग्लाइसीमिया लिखा है। (The report says hypoglycemia.) | रिपोर्ट में हाइपोग्लाइसीमिया लिखा है। | Hindi | 6 |
| [F103](https://sunilsk17.github.io/OffScript/voice-bugs/#F103) Hypoglycemia is garbled in eight more Indian languages | High | अहवालात hypoglycemia लिहिले आहे. | हवालात पॉलीगॅलमिया लिहिले आहे | अहवालात हायपोग्लायसेमिया लिहिले आहे. (The report says hypoglycemia.) | ਰਿਪੋਰਟ ਵਿੱਚ hypoglycemia ਲਿਖਿਆ ਹੈ। | Marathi, Bengali, Tamil, Telugu, Kannada, Malayalam, Gujarati, Punjabi, Odia | 21 |
| [F104](https://sunilsk17.github.io/OffScript/voice-bugs/#F104) The British spelling hyperglycaemia is said as other words | High | The report says hyperglycaemia. | The report says, Spar Gramea. | The report says hyperglycaemia. | The report says hypoglycemia. | English | 9 |
| [F106](https://sunilsk17.github.io/OffScript/voice-bugs/#F106) Hypothyroidism loses its middle | High | The report says hypothyroidism. | The report says, "Hopithylodism." | The report says hypothyroidism. | The report says hyperthyroidism. | English | 8 |
| [F107](https://sunilsk17.github.io/OffScript/voice-bugs/#F107) Dobutamine was heard once as another medicine, Doxylamine | Medium | The label says dobutamine. | The label says, Doxylamine. | The label says dobutamine. | The label says dopamine. | English | 9 |
| [F108](https://sunilsk17.github.io/OffScript/voice-bugs/#F108) The cancer medicine vinblastine is heard as wind blasting | Medium | The label says vinblastine. | The label says wind blasting. | The label says vinblastine. | The label says chlorpromazine. | English | 9 |
| [F109](https://sunilsk17.github.io/OffScript/voice-bugs/#F109) Aphagia was heard as aphasia, another condition | Medium | The patient has aphagia. | The patient has aphasia. | The patient has aphagia. | The patient has aphasia. | English | 8 |
| [F110](https://sunilsk17.github.io/OffScript/voice-bugs/#F110) Dysphasia in Hindi letters is heard as dysphagia | Medium | रिपोर्ट में डिस्फेसिया लिखा है। | रिपोर्ट में डिस्फेजिया लिखा है। | रिपोर्ट में डिस्फेसिया लिखा है। (The report says dysphasia.) | रिपोर्ट में डिस्फेजिया लिखा है। | Hindi | 3 |

<a id="dates"></a>

## Dates and times guessed from nearby words

A count next to a month name becomes a date, so the number of people changes. Real dates and times in common Indian formats are not read as dates or times.

- **Likely cause (our inference):** The date rule may look only at a month name next to a number from 1 to 31, and not at the words after it.
- **Suggested fix (our inference):** Do not make a date when a counted noun, a thousands comma, lakh or a decimal follows, or when may or march is a verb. Add the common formats: 12/03/26, 05Jan26, 5.30 pm, and times with a local ending.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F58](https://sunilsk17.github.io/OffScript/voice-bugs/#F58) A count after a month becomes a date | Critical | In March 20,500 people died. | In twentieth March five hundred people died. | In March, twenty thousand five hundred people died. | In October, 30 buses broke down. | all 11 | 106 |
| [F59](https://sunilsk17.github.io/OffScript/voice-bugs/#F59) The verbs may and march next to a number become a date | Critical | Of the 40 hurt, 12 may die. | Of the forty hurt twelveth May die | Of the forty hurt, twelve may die. |  | English | 18 |
| [F35](https://sunilsk17.github.io/OffScript/voice-bugs/#F35) A date with a two-digit year is not said as a date | High | Your visit is on 12/03/26. | Your visit is on twelve by zero three by twenty six. | Your visit is on twelve March twenty twenty-six. | Your visit is on 12/03/2026. | all 11 | 62 |
| [F10](https://sunilsk17.github.io/OffScript/voice-bugs/#F10) AM and the range word are not said | High | समय: 12:05 AM. | समय बारह बजकर पाँच मिनट। | The same time, with a word for night or A M. |  | all 11 | 44 |
| [F36](https://sunilsk17.github.io/OffScript/voice-bugs/#F36) A full hour with a local ending is said as ten zero | High | দোকান 10:00টায় খোলে। | দোকান দশ শূন্যটায় খোলে | The shop opens at ten o'clock (in Bengali). |  | Bengali, Telugu, Kannada, Malayalam, Marathi | 30 |
| [F68](https://sunilsk17.github.io/OffScript/voice-bugs/#F68) Marathi 10 वा. (10 o'clock) is said as tenth | High | बैठक स. 10 वा. आहे. | बैठक स दहावा आहे | The meeting is at ten o'clock in the morning (in Marathi): सकाळी दहा वाजता. | बैठक सकाळी 10 वाजता आहे. | Marathi | 17 |
| [F71](https://sunilsk17.github.io/OffScript/voice-bugs/#F71) A time typed as 5.30 is said as five point three zero | Medium | Come at 5.30 pm today. | Come at five point three zero p m today. | Come at five thirty P M today. | Come at 5:30 pm today. | all 11 | 37 |
| [F84](https://sunilsk17.github.io/OffScript/voice-bugs/#F84) A Bible verse like 5:14 is said as a clock time in eight Indian languages | Medium | मत्ती 5:14 पढ़िए। | मत्ती पाँच बजकर चौदह मिनट पढ़िए। | मत्ती अध्याय पाँच पद चौदह पढ़िए। (Read Matthew chapter five, verse fourteen.) | मत्ती अध्याय 5 पद 14 पढ़िए। | Hindi, Tamil, Telugu, English, Marathi, Kannada, Bengali, Gujarati, Punjabi | 31 |
| [F72](https://sunilsk17.github.io/OffScript/voice-bugs/#F72) 5:30 with the local word for o'clock says o'clock twice | Medium | கூட்டம் மாலை 5:30 மணிக்கு. | கூட்டம் மாலை ஐந்து மணி முப்பது நிமிடம் மணிக்கு | At five thirty, with the word for o'clock said once (in Tamil). |  | Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada, Malayalam, Punjabi, Odia | 27 |
| [F55](https://sunilsk17.github.io/OffScript/voice-bugs/#F55) Dates as banks type them are spelled out | Medium | Paid on 05Jan26. | Paid on zero five J A N two six | Paid on five January twenty twenty-six. |  | English | 6 |

<a id="capitals"></a>

## Words in capitals or without an apostrophe

Ordinary words in capitals are spelled out letter by letter. DONT, CANT and Dont can lose the not, so the sentence says the opposite.

- **Likely cause (our inference):** Words in capitals may be treated as short forms such as OTP, and DONT without its apostrophe may not be known.
- **Suggested fix (our inference):** Look the word up in a word list before spelling it out. When the whole line is in capitals, do not treat capitals as a sign of a short form. Read dont, cant and dnt as don't and can't.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F29](https://sunilsk17.github.io/OffScript/voice-bugs/#F29) DONT and CANT in capitals lose the not | Critical | DONT touch the wire. | Only touch the wire. | Don't touch the wire. |  | English | 24 |
| [F30](https://sunilsk17.github.io/OffScript/voice-bugs/#F30) Dont or Don´t at the start is sometimes said as Do | Critical | Dont pay him now. | Do pay him now. | Don't pay him now. | Do not take this tablet. | English | 24 |
| [F87](https://sunilsk17.github.io/OffScript/voice-bugs/#F87) Notices in capitals that start with IT IS or WHO are spelled out | High | IT IS SAFE TO EAT | I T I S S A to eat | It is safe to eat. | It is safe to eat | English | 47 |
| [F94](https://sunilsk17.github.io/OffScript/voice-bugs/#F94) HYPOGLYCEMIA in capitals is spelled out, and letters are lost | High | कृपया हे लिहून घ्या: HYPOGLYCEMIA. | कृपया हे लिहून घ्या एच वाय पी ओ जी एस ई ए | कृपया हे लिहून घ्या: हायपोग्लायसेमिया. (Please write this down: hypoglycemia.) | कृपया हे लिहून घ्या: hypoglycemia. | Marathi, Hindi, Gujarati, Punjabi, English, Bengali, Tamil | 30 |
| [F40](https://sunilsk17.github.io/OffScript/voice-bugs/#F40) NOT in capitals is spelled out in Hindi | High | यह पानी NOT safe है। | ये पानी एन ओ टी सेफ है। | This water is not safe (in Hindi), with “not” said as one word. |  | Hindi | 10 |
| [F92](https://sunilsk17.github.io/OffScript/voice-bugs/#F92) PUSH and PULL in capitals are spelled out in Hindi and Marathi | Medium | दारावर PUSH लिहिले आहे. | दारावर पी यू एस एच लिहिले आहे | दारावर पुश लिहिले आहे. (It says push on the door.) | दारावर push लिहिले आहे. | Hindi, Marathi | 24 |
| [F53](https://sunilsk17.github.io/OffScript/voice-bugs/#F53) Many exclamation or question marks add made-up sounds | Medium | STOP!!! Do not go. | S T E S Do not go | Stop! Do not go. |  | English, Hindi, Tamil | 13 |
| [F54](https://sunilsk17.github.io/OffScript/voice-bugs/#F54) SMS spelling dnt is spelled out, so the not is lost | Medium | Dnt pay him. | D N T pay him. | Don't pay him. |  | English | 6 |

<a id="dictionary"></a>

## Matching in the pronunciation dictionary

An entry changes the inside of a longer word, misses the same word typed in another way, or changes an ordinary word because case is ignored.

- **Likely cause (our inference):** The word boundary may count Indian vowel signs and the virama as the end of a word, as a plain &#92;b does in some regex engines. The text and the entries do not seem to be normalised in the same way.
- **Suggested fix (our inference):** Match on whole grapheme clusters and count combining marks as part of the word. Put both sides in Unicode NFC form. Let each entry say if case matters.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F1](https://sunilsk17.github.io/OffScript/voice-bugs/#F1) A vowel sign or virama is treated as the end of a word | Critical | आज रामायण का पाठ है। (dictionary: राम → आम) | आज अमायण का पाठ है। | आज रामायण का पाठ है। |  | Hindi, Marathi, Bengali, Tamil, Telugu, Kannada, Gujarati, Punjabi | 36 |
| [F9](https://sunilsk17.github.io/OffScript/voice-bugs/#F9) The dictionary boundary bug also happens in Malayalam and Odia | Critical | രാമായണം വായിക്കാം. (dictionary: രാമ → മാങ്ങ) | മാങ്ങായണം വായിക്കാം | രാമായണം വായിക്കാം |  | Malayalam, Odia | 6 |
| [F2](https://sunilsk17.github.io/OffScript/voice-bugs/#F2) An entry misses the same word typed with other code points | High | Your code is Béta 5 (dictionary: Béta → Mango) | Your code is beta five (é is typed as e and U+0301, so the entry for Béta is missed) | Your code is mango five. The entry must work for each spelling that looks the same. | Your code is Béta 5 | all 11 | 44 |
| [F3](https://sunilsk17.github.io/OffScript/voice-bugs/#F3) Dictionary matching ignores case | High | Please call us if it is late. (dictionary: US → United States, IT → information technology) | Please call United States if information technology is late. | Please call us if it is late. |  | English | 2 |
| [F5](https://sunilsk17.github.io/OffScript/voice-bugs/#F5) A hyphen counts as a word break (may be intended) | Medium | This ticket is non-refundable. (dictionary: no → number, non → noon) | This ticket is noon refundable. | This ticket is non-refundable. |  | English | 4 |

<a id="tags"></a>

## Feeling tags, sound tags and words that show feeling

A tag that comes from a customer's name or from a dictionary entry changes the tone of the message. A broken or unknown tag is read aloud or becomes a sound. One tag hardly changes the voice, and words such as Nooooo or শ্শ্শ (shh) break into made-up sounds.

- **Likely cause (our inference):** Tags may be read after the dictionary and the customer's text are added, with loose matching.
- **Suggested fix (our inference):** Give developers a way to switch tags off for a request, or to send tags outside the text. Do not read tags in dictionary entries. Return a warning for each unknown or broken tag. Say a stretched word as one long word.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F111](https://sunilsk17.github.io/OffScript/voice-bugs/#F111) A feeling or sound tag that touches a number changes the number | Critical | It is -&#60;happy&#62;5&#60;/happy&#62; degrees now. | It is five degrees now. | It is minus five degrees now. | It is &#60;happy&#62;-5&#60;/happy&#62; degrees now. | all 11 | 238 |
| [F76](https://sunilsk17.github.io/OffScript/voice-bugs/#F76) A feeling tag in a customer’s name makes the whole message angry, also when the tag is broken | High | आशा जोशी &#60;ANGRY&#62;, या वस्तूची किंमत ₹4,719 निश्चित केली आहे. | आशा जोशी या वस्तूची किंमत चार हजार सातशे एकोणीस रुपीस निश्चित केली आहे (the words are right, but the voice sounds angry) | The same words, in the voice’s normal calm tone. | आशा जोशी 😡😡, या वस्तूची किंमत ₹4,719 निश्चित केली आहे. | Hindi, Marathi, Tamil | 20 |
| [F86](https://sunilsk17.github.io/OffScript/voice-bugs/#F86) &#91;CRY&#93; sometimes adds more than 2.5 seconds of crying before a one-second line | Medium | &#91;CRY&#93; तुमचे पार्सल आले आहे. | तुमचे पार्सल आले आहे (the words are right, but in 9 of 50 takes the clip is more than 2.5 seconds longer) | तुमचे पार्सल आले आहे. (Your parcel has come, after a short cry.) | तुमचे पार्सल आले आहे. | Marathi, Telugu, Tamil, Gujarati, Hindi | 60 |
| [F99](https://sunilsk17.github.io/OffScript/voice-bugs/#F99) A stretched word such as Nooooo breaks in two | Medium | Nooooo, do not open that door. | No, ooh, do not open that door. | Nooooo, do not open that door. (One long no.) | No, do not open that door. | English, Bengali, Marathi, Tamil | 22 |
| [F98](https://sunilsk17.github.io/OffScript/voice-bugs/#F98) A Bengali shh (শ্শ্শ) is said as made-up words | Medium | শ্শ্শ, আস্তে কথা বলো। | আই মিচিস আস্তে কথা বলো | শ্&#91;U+200C&#93;শ্&#91;U+200C&#93;শ্&#91;U+200C&#93;, আস্তে কথা বলো। (Shh, speak softly.) | আস্তে কথা বলো। | Bengali | 21 |
| [F97](https://sunilsk17.github.io/OffScript/voice-bugs/#F97) The &#60;confused&#62; tag hardly changes how the voice sounds | Medium | &#60;confused&#62;रुको, मुझे समझ नहीं आ रहा, यह कौन सी ट्रेन है? | रुको मुझे समझ नहीं आ रहा ये कौन सी ट्रेन है | The same words, in a confused voice. |  | Bengali, English, Gujarati, Hindi, Kannada, Marathi, Punjabi, Tamil, Telugu | 18 |
| [F77](https://sunilsk17.github.io/OffScript/voice-bugs/#F77) A feeling tag hidden in a dictionary entry makes the voice whisper, with no warning | Medium | &#91;dictionary: verification → &#60;whisper&#62;verification&#93; verification verification verification verification verific... | The five words, but in a whisper | Verification, five times, in a normal voice. |  | Telugu, Tamil | 12 |
| [F78](https://sunilsk17.github.io/OffScript/voice-bugs/#F78) A hidden character inside a tag makes the voice read the tag aloud | Medium | &#60;hap&#91;U+200B&#93;py&#62; Your parcel is here. | Less than happy. Greater than. Your parcel is here. | Your parcel is here. | Your parcel is here. | English | 8 |
| [F79](https://sunilsk17.github.io/OffScript/voice-bugs/#F79) An unknown sound tag &#91;YAWN&#93; becomes a made-up sound, with no warning | Medium | Your parcel is here. &#91;YAWN&#93; | Your parcel is here. Ah. Wow. | Your parcel is here. Yawn. (Or no extra sound, with a warning.) |  | English | 4 |

<a id="short"></a>

## Units and short forms

A short form is given the wrong full form, or is read as loose letters: 5 g, 30s, ₹2L, Cr, MV, CM, Md., No. and மி.கி..

- **Likely cause (our inference):** Short forms may be expanded from one list, without looking at the words around them or at capitals.
- **Suggested fix (our inference):** Choose the full form from what is around it: a rupee sign before L or Cr, a name after CM or Md., a number after No. Keep case for units (mV is not MV). Add the short forms used in each local script.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F34](https://sunilsk17.github.io/OffScript/voice-bugs/#F34) 5 g is said as the letter G | High | Give 2 g of the powder. | Give two g of the powder. | Give two grams of the powder. | Add 5 grams salt. | all 11 | 102 |
| [F24](https://sunilsk17.github.io/OffScript/voice-bugs/#F24) "No." in a case number can be said as "nine" | High | आपातकाल: FIR No. 0045/2026. | आपातकाल एफ आई आर नौ शून्य शून्य चार पाँच बाई दो हज़ार छब्बीस। | F I R number, then zero zero four five (in Hindi). “No.” was read as the Hindi word for nine. |  | all 11 | 88 |
| [F63](https://sunilsk17.github.io/OffScript/voice-bugs/#F63) Initials after a number are said as units | High | In 2021 CM Stalin took office. | In two thousand and twenty one, Centimeter Stalin took office. | In twenty twenty-one, C M Stalin took office. |  | English, Hindi, Tamil, Telugu, Bengali, Marathi, Kannada, Gujarati | 73 |
| [F38](https://sunilsk17.github.io/OffScript/voice-bugs/#F38) Short weekdays become other words | High | डॉक्टर Thu को मिलेंगे। | डॉक्टर थू को मिलेंगे। | The doctor will see you on Thursday (in Hindi). |  | Hindi, English, Tamil, Telugu, Bengali | 39 |
| [F42](https://sunilsk17.github.io/OffScript/voice-bugs/#F42) ₹2L and ₹3Cr are said without lakh and crore | High | Pay ₹2L only. | Pay two rupees L only | Pay two lakh rupees only. |  | English, Hindi, Tamil, Telugu, Bengali | 36 |
| [F89](https://sunilsk17.github.io/OffScript/voice-bugs/#F89) Md. (Mohammed) in a name is said as the letters M D | High | Call Md. Imran now. | Call M D Imran now | Call Mohammed Imran now. | Call Mohammed Imran now. | English, Bengali, Tamil, Hindi | 34 |
| [F64](https://sunilsk17.github.io/OffScript/voice-bugs/#F64) 5 MV is said as five millivolt | High | The line is 5 MV now. | The line is five millivolt now. | The line is five megavolts now. |  | English, Hindi, Tamil, Telugu, Bengali, Kannada, Marathi | 30 |
| [F37](https://sunilsk17.github.io/OffScript/voice-bugs/#F37) 30s is said as three zeros | High | Hold your breath for 30s now. | Hold your breath for three zeros now. | Hold your breath for thirty seconds now. | The flight takes 1 hour 45 minutes. | English | 23 |
| [F67](https://sunilsk17.github.io/OffScript/voice-bugs/#F67) Exp on a medicine pack is said as other letters | High | Exp: 05/2026. | A X P zero five by twenty twenty six | Expiry: May twenty twenty-six. | Expires in May 2026. | English, Hindi, Tamil, Telugu | 21 |
| [F74](https://sunilsk17.github.io/OffScript/voice-bugs/#F74) &#36;3bn is said as three US dollars B N | High | The fund has &#36;3bn now. | The fund has three US dollars B N now. | The fund has three billion dollars now. |  | English | 12 |
| [F57](https://sunilsk17.github.io/OffScript/voice-bugs/#F57) ug is not said as micrograms | High | Take 5 ug now. | Take five agg now | Take five micrograms now. |  | English, Hindi | 11 |
| [F50](https://sunilsk17.github.io/OffScript/voice-bugs/#F50) Cr and Dr in a passbook are said as crore and Doctor | High | Balance: ₹900 Cr. | Balance nine hundred crore rupees | Balance: nine hundred rupees credit. |  | English, Hindi | 10 |
| [F69](https://sunilsk17.github.io/OffScript/voice-bugs/#F69) Short forms in local script are said as made-up sounds | Medium | காய்ச்சலுக்கு 500 மி.கி. எடுக்கவும். | காய்ச்சலுக்கு ஐநூறு மிகி எடுக்கவும் | Take five hundred milligrams for fever (in Tamil): மில்லிகிராம். |  | Tamil, Gujarati, Telugu, Kannada, Malayalam, Bengali | 40 |
| [F95](https://sunilsk17.github.io/OffScript/voice-bugs/#F95) Stage II of an illness loses the two in Punjabi | Medium | ਕਿਰਪਾ ਕਰਕੇ ਇਹ ਲਿਖ ਲਓ: Stage II hypertension। | ਕਿਰਪਾ ਕਰਕੇ ਇਹ ਲਿਖ ਲਓ ਸਟੇਜ ਟੀ ਈ ਹਾਈਪਰਟੈਨਸ਼ਨ। | ਕਿਰਪਾ ਕਰਕੇ ਇਹ ਲਿਖ ਲਓ: ਸਟੇਜ ਟੂ ਹਾਈਪਰਟੈਨਸ਼ਨ। (Please write this down: stage two hypertension.) | ਕਿਰਪਾ ਕਰਕੇ ਇਹ ਲਿਖ ਲਓ: Stage 2 hypertension। | Gujarati, Punjabi, Tamil, Kannada, Marathi, Hindi, Bengali, Telugu, English | 26 |
| [F46](https://sunilsk17.github.io/OffScript/voice-bugs/#F46) Short forms in names and addresses are said wrong | Medium | I. M. Singh called you. | I am Singh called you | I M Singh called you. |  | English | 12 |
| [F70](https://sunilsk17.github.io/OffScript/voice-bugs/#F70) Bengali মিঃ (Mr) is heard as Miss, and মোঃ as another word | Medium | মিঃ দাস এসেছেন। | মিস দাস এসেছেন | Mister Das has come (in Bengali). |  | Bengali | 12 |
| [F75](https://sunilsk17.github.io/OffScript/voice-bugs/#F75) Re. 1 and 1 st are said as loose letters | Medium | Pay Re. 1 only today. | P E A R one only today | Pay one rupee only today. | Pay one rupee only today. | English | 12 |
| [F4](https://sunilsk17.github.io/OffScript/voice-bugs/#F4) MG Road is read as milligram Road | Medium | Visit shop.example.in or write 42 MG Road Bengaluru | Visit shop dot example dot in or write forty two milligram Road Bengaluru | forty two M G Road, Bengaluru |  | English | 2 |

<a id="native"></a>

## Indian signs, spellings and mixed languages

Signs and spellings that are common in India (ॐ, ੴ, ৳, ૱, ā, ఱ) become other sounds, or the amount next to them is read digit by digit.

- **Likely cause (our inference):** These characters may be rare in the training text and may have no rule of their own. In messages with two languages, one language code seems to decide how every number is said.
- **Suggested fix (our inference):** Add spoken forms for these signs and use the ₹ number rules for ৳, ૱ and ௹, with the right currency word. Read ā and ī as a and i when nothing better is known. Choose the language of a number from the script around it.

| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |
|---|---|---|---|---|---|---|---:|
| [F88](https://sunilsk17.github.io/OffScript/voice-bugs/#F88) Names with marks such as ā and ī are spelled out or become other words | High | Read the Gītā daily. | Read the GT Daily. | Read the Gita daily. | Read the Gita daily. | English, Hindi, Marathi, Telugu, Kannada, Tamil, Bengali, Gujarati, Punjabi | 94 |
| [F80](https://sunilsk17.github.io/OffScript/voice-bugs/#F80) The Om sign ॐ is said as another sound, or not at all | High | मंदिर में ॐ लिखा है। | मंदिर में और लिखा है। | मंदिर में ओम लिखा है। (Om is written in the temple.) | मंदिर में ओम लिखा है। | Hindi, Gujarati, Marathi, Tamil, Telugu, Kannada, Bengali, Punjabi, English | 90 |
| [F82](https://sunilsk17.github.io/OffScript/voice-bugs/#F82) The taka sign ৳ becomes a made-up word, and the amount is said digit by digit | High | ৳2,400 বাকি আছে। | কেমোপ দুই চারশো বাকি আছে | দুই হাজার চারশো টাকা বাকি আছে। (Two thousand four hundred taka are due.) | 2,400 টাকা বাকি আছে। | Bengali, English, Hindi | 32 |
| [F85](https://sunilsk17.github.io/OffScript/voice-bugs/#F85) Gujarati typed in English letters: Be (two) is said as the English word be | High | Be kalak rah jovo. | બી કલાક રાહ જુઓ | બે કલાક રાહ જુઓ. (Wait two hours.) | બે કલાક રાહ જુઓ. | Gujarati | 24 |
| [F81](https://sunilsk17.github.io/OffScript/voice-bugs/#F81) The Sikh sign ੴ is said as loose English letters or other sounds | High | ੴ ਸਤਿ ਨਾਮੁ। | ਆਈ ਸੀ ਯੂ ਸਤਨਾਮ | ਇੱਕ ਓਅੰਕਾਰ ਸਤਿ ਨਾਮੁ। (Ik Onkar, Sat Naam.) | ਇੱਕ ਓਅੰਕਾਰ ਸਤਿ ਨਾਮੁ। | Punjabi, Hindi, English | 21 |
| [F93](https://sunilsk17.github.io/OffScript/voice-bugs/#F93) In a message with two Indian languages, times and amounts are said in the wrong one (may be intended) | Medium | बस आ गई है। பஸ் 7:45 மணிக்கு புறப்படும். | बस आ गई है बस सात बजकर पैंतालीस मिनट मणि की परुपेड़ूं | बस आ गई है। பஸ் ஏழு மணி நாற்பத்தைந்து நிமிடத்திற்கு புறப்படும். (The time in Tamil, like the sentence around it.) | பஸ் 7:45 மணிக்கு புறப்படும். | Kannada, Tamil, Hindi, Telugu, Bengali, Marathi, Gujarati, Punjabi | 53 |
| [F91](https://sunilsk17.github.io/OffScript/voice-bugs/#F91) The older Telugu letter ఱ breaks the word | Medium | బఱ్ఱె పాలు ఇచ్చింది. | బట్రమిట్ పాలు ఇచ్చింది | బర్రె పాలు ఇచ్చింది. (The buffalo gave milk.) | బర్రె పాలు ఇచ్చింది. | Telugu | 32 |
| [F90](https://sunilsk17.github.io/OffScript/voice-bugs/#F90) The accent marks of a Vedic mantra add sounds that are not in the text | Medium | शं नो॑ मि॒त्रः शं वरु॑णः। | शं नोणमिलत्रः शं वरुणणः | शं नो मित्रः शं वरुणः। (The marks show the tone. They add no sound.) | शं नो मित्रः शं वरुणः। | Hindi, Marathi | 27 |
| [F83](https://sunilsk17.github.io/OffScript/voice-bugs/#F83) The Gujarati and Tamil rupee signs ૱ and ௹ lose the rupees, and the amount is said digit by digit | Medium | ભાડું ૱750 છે. | ભાડું સાત પાંચ શૂન્ય છે | ભાડું સાતસો પચાસ રૂપિયા છે. (The rent is seven hundred and fifty rupees.) | ભાડું ₹750 છે. | Gujarati, Tamil | 24 |

## Limits

- We tested one model over four days. The voice can change after that.
- The patterns are our grouping. Two findings in one pattern can have different causes, and some findings could fit in two patterns.
- We looked for faults on purpose. These numbers do not say how often the voice is wrong in normal use.
- The amount of evidence differs. Some findings have over 300 clips, and F3, F4, F5, F7, F9, F11, F51, F54, F55 and F79 have 6 or fewer. For Tamil, most findings were tried with one voice only.
- Numbers are hard to check from a transcript. In F12, 17 other mismatches were mistakes of the transcriber and we did not count them as faults. In F15 the transcriber could also be wrong, but a listener heard the fault too.
- F5 and F93 may be intended behaviour. We list them because the result can surprise a developer.
- F76 and F77 are about tone and F86 is about length. We measured the sound for these, because a transcript does not show them.
- The transcript sometimes has its own mistakes in other words, such as Trent for Rent in F60 and Humility for Humidity in F62. Those words are not part of the finding.

This file is made by a script from `voice-bugs/data`. Change the data or the script, not this file.
