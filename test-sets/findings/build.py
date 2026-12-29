"""Copies the evidence of each finding out of the saved runs into one folder: every request and reply, the clips, and a report.

    python private/findings/build.py             # from the saved runs, on the machine that made them
    python private/findings/build.py --unpack    # after `teamsync pull`: turns the packed audio back into clips

The audio is packed as text (clips.json), because the team dataset takes text. Clips are written to out/findings/.
"""
import json
import shutil
import sys
from base64 import b64decode, b64encode
from pathlib import Path

HERE = Path(__file__).parent
RUNS = HERE.parent.parent / "out" / "skill-runs"
CLIPS = HERE.parent.parent / "out" / "findings"
BOUNDARY, TYPING = "2026-12-28-092509-api-live", "2026-12-28-111143-api-live"

FINDINGS = [     # id, title, severity, what is wrong, run, checks
    ("F1", "A vowel sign or virama is treated as the end of a word", "Critical",
     "A dictionary entry rewrites the inside of a longer Indian-script word, and an entry ending in a vowel sign or virama is never applied. Seen in hi, mr, bn, ta, te, kn, gu, pa.",
     BOUNDARY, [f"N-{n}" for n in (*range(1, 13), 15, 16, 17, 18, 52, 89)]),
    ("F2", "An entry misses the same word typed with other code points", "High",
     "Matching is by exact code points (no Unicode normalisation). Seen in en, hi, bn, ta, te, kn, ml, mr, pa, od, and in gu with a zero-width non-joiner.",
     TYPING, [f"N-{n}" for n in range(1, 22, 2)]),
    ("F3", "Dictionary matching ignores case", "High", "Entries US and IT also replace the ordinary words us and it.", BOUNDARY, ["N-25"]),
    ("F4", "MG Road is read as milligram Road", "Medium", "No dictionary involved. A common Indian address is changed.", TYPING, ["N-56"]),
    ("F5", "A hyphen counts as a word break (may be intended)", "Medium", "Entries no and non replace one half of no-show and non-refundable.", BOUNDARY, ["N-22"]),
    ("F6", "A line break between list items adds a long silence", "Medium",
     "Twelve items take 20 to 37 s with line breaks against 6 to 12 s with commas or spaces: 13 to 18 s of it is silence. Measured in the audio, all 11 languages. The guide says a line break is a longer pause; the size is the problem.",
     [('2026-12-28-143719-api-live', ['N-9']), ('2026-12-28-144508-api-live', ['N-42', 'N-43', 'N-44', 'N-45', 'N-46']), ('2026-12-28-150303-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5'])], None),
    ("F7", "A long Tamil passage comes back without whole sentences (listen to confirm)", "High",
     "At about 250 and 500 characters, sentences in the text are missing from the transcript, with no warning. Not yet checked by ear.",
     [('2026-12-28-144508-api-live', ['N-23'])], None),
    ('F8', 'Kannada amounts lose the fifty (listen to confirm)', 'Critical',
     '₹1,250.50 is said as 1200.5 and ₹2,450.00 as 2400, with two voices. Three transcription modes agree. Listen to confirm.',
     [('2026-12-28-170819-api-live', ['N-7']), ('2026-12-28-172209-api-live', ['N-29'])], None),
    ('F9', 'The dictionary boundary bug also happens in Malayalam and Odia', 'Critical',
     'Extends F1: an entry rewrites the inside of a longer word. The control without a dictionary is correct.',
     [('2026-12-28-170819-api-live', ['N-45', 'N-46'])], None),
    ('F10', 'AM and the range word are not said', 'High',
     "12:05 AM is said as 'twelve five' with no AM or night word in all 10 Indic languages; 00:30 becomes 'twelve thirty'; 9:45-10:15 has no 'to' in all 11.",
     [('2026-12-28-172209-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11'])], None),
    ('F11', 'A Tamil passage drops the potato sentence (listen to confirm)', 'High',
     'Missing in three full passages, one voice at two paces. Flour is also missing in one.',
     [('2026-12-28-170819-api-live', ['N-26'])], None),
    ('F12', 'Long numbers may be said with a digit missing or extra (listen to confirm)', 'Critical',
     '21 clips where every transcription disagrees with the text, e.g. Tamil 0007 heard as 007 in two clips of one voice. 17 more mismatches were transcriber errors.',
     [('2026-12-28-170819-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22']), ('2026-12-28-172209-api-live', ['N-34', 'N-35', 'N-36', 'N-37', 'N-38', 'N-39', 'N-40', 'N-41', 'N-42', 'N-43', 'N-44'])], None),
    ('F13', '5 µg is said as 5 g', 'Critical',
     'The micro sign is dropped, so a microgram dose becomes grams. All 11 languages, two voices (Tamil: one voice), three transcription modes (Malayalam first voice says only the number).',
     [('2026-12-28-182543-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22']), ('2026-12-28-183041-api-live', ['N-45', 'N-46', 'N-47', 'N-48', 'N-49', 'N-50', 'N-51', 'N-52', 'N-53', 'N-54', 'N-55'])], None),
    ('F14', 'The half in 1½ is not said', 'Critical',
     '1½ is said as 1 in all 11 languages, three transcription modes. In an earlier run a lone ½ was also missing.',
     [('2026-12-28-183041-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22'])], None),
    ('F15', 'Kannada may lose the tens after a hundred (listen to confirm)', 'Critical',
     '150, 250, 120/80 and ₹3,650.75 are heard as 100, 200, 100/80 and 3600.75. These tens fuse with the hundred in Kannada speech, so the transcriber could be at fault. Extends F8.',
     [('2026-12-28-182543-api-live', ['N-7', 'N-18']), ('2026-12-28-183041-api-live', ['N-7', 'N-40', 'N-51'])], None),
    ('F16', '½, ¼ and ¾ are silent', 'Critical',
     "'½ tablet' is said as 'tablet', so half a tablet is heard as a tablet. ¼ and ¾ the same; 2½ ml loses the half. All 11 languages, two voices (Tamil: one voice), three transcription modes.",
     [('2026-12-28-193750-api-live', ['N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33']), ('2026-12-28-194504-api-live', ['N-45', 'N-46', 'N-47', 'N-48', 'N-49', 'N-50', 'N-51', 'N-52', 'N-53', 'N-54', 'N-55'])], None),
    ('F17', 'A minus or negative mark in a result is dropped', 'Critical',
     "'O-' is said as 'O', 'AB−' as 'AB', 'Malaria (-)' as 'Malaria'. All 11 languages, two voices (Tamil: one voice). '-ve' is read as letters ('HIV V'). O+ keeps its plus.",
     [('2026-12-28-193750-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11']), ('2026-12-28-194504-api-live', ['N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33'])], None),
    ('F18', 'Up and down arrows are silent', 'Critical',
     "'BP ↓' is said as 'BP' and 'Sugar ↑' as 'Sugar', so the direction of the result is lost. All 11 languages, two voices (Tamil: one voice).",
     [('2026-12-28-193750-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22']), ('2026-12-28-194504-api-live', ['N-34', 'N-35', 'N-36', 'N-37', 'N-38', 'N-39', 'N-40', 'N-41', 'N-42', 'N-43', 'N-44'])], None),
    ('F19', 'Powers and the micro sign are lost in units', 'Critical',
     "'10⁶ IU' is said as '10 IU', '0.1 µg/kg/min' as '0.1 g per kg per min', '/µL' as 'per L', '/mm³' drops the cube.",
     [('2026-12-28-193750-api-live', ['N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33']), ('2026-12-28-194504-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11', 'N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22', 'N-45', 'N-46', 'N-47', 'N-48', 'N-49', 'N-50', 'N-51', 'N-52', 'N-53', 'N-54', 'N-55'])], None),
    ('F20', 'A true minus sign (U+2212) is silent', 'Critical',
     "'x = −7' is said as 'x equals seven' and '−5 × −3' as 'five times three'. The same text with a plain hyphen says 'minus'. All 11 languages, two voices (Tamil: one voice), three transcription modes.",
     [('2026-12-28-213712-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22']), ('2026-12-28-214715-api-live', ['N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33', 'N-34', 'N-35', 'N-36', 'N-37', 'N-38', 'N-39', 'N-40', 'N-41', 'N-42', 'N-43', 'N-44', 'N-56', 'N-57', 'N-58', 'N-59', 'N-60', 'N-61', 'N-62', 'N-63', 'N-64', 'N-65', 'N-66']), ('2026-12-28-220458-api-live', ['N-1', 'N-3', 'N-5', 'N-7', 'N-9', 'N-11', 'N-13', 'N-15', 'N-17', 'N-19', 'N-21'])], None),
    ('F21', 'Powers and factorial are silent', 'Critical',
     "'10⁻³' is said as 'ten', 'x² + y² = z²' as 'x plus y equals z', 'E = mc²' as 'E equals MC', '5! = 120' as 'five equals 120', '∛27' as '27'. 'x^2' is read correctly. All 11 languages, two voices (Tamil: one voice). Extends F19.",
     [('2026-12-28-213712-api-live', ['N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33']), ('2026-12-28-214715-api-live', ['N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33', 'N-34', 'N-35', 'N-36', 'N-37', 'N-38', 'N-39', 'N-40', 'N-41', 'N-42', 'N-43', 'N-44', 'N-67', 'N-68', 'N-69', 'N-70', 'N-71', 'N-72', 'N-73', 'N-74', 'N-75', 'N-76', 'N-77']), ('2026-12-28-220458-api-live', ['N-1', 'N-3', 'N-5', 'N-7', 'N-9', 'N-11', 'N-13', 'N-15', 'N-17', 'N-19', 'N-21'])], None),
    ('F22', 'Subscript numbers in chemical formulas are silent', 'Critical',
     "'H₂SO₄' is said as 'H S O' and 'LPG C₃H₈' as 'LPG C H'. Plain 'H2SO4' is read correctly. All 11 languages.",
     [('2026-12-28-214715-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11', 'N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33']), ('2026-12-28-220458-api-live', ['N-1', 'N-3', 'N-5', 'N-7', 'N-9', 'N-11', 'N-13', 'N-15', 'N-17', 'N-19', 'N-21'])], None),
    ('F23', 'A number range is read as one string of digits', 'Critical',
     "'12-15 men' is said as 'one two one five men' (heard as 1215) and '10-12 people' as 'one zero one two'. All 11 languages. With an en dash it says 'twelve fifteen', still no 'to'.",
     [('2026-12-28-214715-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22']), ('2026-12-28-220458-api-live', ['N-1', 'N-3', 'N-5', 'N-7', 'N-9', 'N-11', 'N-13', 'N-15', 'N-17', 'N-19', 'N-21'])], None),
    ('F24', '"No." in a case number can be said as "nine"', 'High',
     "In 'FIR No. 0045/2026' the word No. is said as 'nine' (hi, pa, od), a bare 'no', or merged into a made-up word (Marathi; Malayalam once). Without 'No.' the number is correct in all 11.",
     [('2026-12-28-214715-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22']), ('2026-12-28-220458-api-live', ['N-2', 'N-4', 'N-6', 'N-8', 'N-10', 'N-12', 'N-14', 'N-16', 'N-18', 'N-20', 'N-22'])], None),
    ('F25', 'A minus before the rupee sign is silent', 'Critical', "'Your balance is -₹500' is said as 'Your balance is five hundred rupees', so a debt sounds like money in the account. All 11 languages, two voices (Tamil: one voice), repeated. '-Rs.500', '- ₹500', '-$20', '–₹75' and '-₹1.5 lakh' lose it too. '₹-500' and '-2%' keep the minus. Different from F20: this is the plain hyphen of a keyboard.", [('2026-12-29-032750-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11']), ('2026-12-29-032207-api-live', ['N-8', 'N-9']), ('2026-12-29-032747-api-live', ['N-6', 'N-7', 'N-12'])], None),
    ('F26', 'Words in styled letters are silent', 'Critical', "Bold, italic, typewriter, boxed and full-width letters of chat apps are left out. In 5 of 84 clips Sarvam gave a general warning about sound quality; it never named the missing words. '𝗗𝗼 𝗻𝗼𝘁 share your OTP' is said as 'Share your OTP', and 'Your loan is 𝗿𝗲𝗷𝗲𝗰𝘁𝗲𝗱 by the bank' as 'Your loan is by the bank'. A whole message in bold is accepted and no words are heard. All 11 languages, two voices (Tamil: one voice).", [('2026-12-29-031415-api-live', ['N-1', 'N-2', 'N-3', 'N-4']), ('2026-12-29-032109-api-live', ['N-11', 'N-12', 'N-13']), ('2026-12-29-032750-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19']), ('2026-12-29-030210-api-live', ['N-4']), ('2026-12-29-034818-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19'])], None),
    ('F27', 'A list without spaces is said as one huge number', 'Critical', "'Call 100,101,108 for help' is said as 'one hundred million one hundred and one thousand one hundred and eight'; 'notes of ₹10,20,50' as 'one lakh two thousand and fifty rupees'. All 11 languages say crores or millions; two voices in en and hi.", [('2026-12-29-031418-api-live', ['N-1', 'N-2', 'N-3']), ('2026-12-29-032109-api-live', ['N-24']), ('2026-12-29-030213-api-live', ['N-35', 'N-36', 'N-37']), ('2026-12-29-030846-api-live', ['N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9'])], None),
    ('F28', 'One-character units are silent: ㎎, ㎖, ㎏, ㎞, ℃', 'Critical', "'Take 5㎎ daily' is said as 'Take five daily'. The dose has no unit. All 11 languages, two voices in the Indian languages (Tamil: one) and English in two sentences. '5 mg' in plain letters is correct.", [('2026-12-29-032109-api-live', ['N-6', 'N-9', 'N-10']), ('2026-12-29-032750-api-live', ['N-20', 'N-21', 'N-22', 'N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28', 'N-29']), ('2026-12-29-034818-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11'])], None),
    ('F29', 'DONT and CANT in capitals lose the not', 'Critical', "'DONT touch the wire' is heard as 'Only touch the wire' or 'Under touch the wire'. The word was never clear in 12 clips, two voices. CANT is spelled out. DONOT and lower-case cant, wont, isnt are said right.", [('2026-12-29-032207-api-live', ['N-27']), ('2026-12-29-031415-api-live', ['N-13']), ('2026-12-29-032747-api-live', ['N-3', 'N-4'])], None),
    ('F30', 'Dont or Don´t at the start is sometimes said as Do (listen to confirm)', 'Critical', "'Dont pay him now' and 'Don´t pay him now' are heard as 'Do pay him now' in some clips and right in others. The transcriber may be at fault, so listen.", [('2026-12-29-031415-api-live', ['N-11', 'N-12', 'N-13']), ('2026-12-29-032207-api-live', ['N-28'])], None),
    ('F31', 'Joined letters copied from a PDF are silent', 'High', "'The ﬁre exit' is said as 'The re-exit', 'the ﬁnal notice' as 'the NAL notice', 'Take ﬁve tablets' as 'Take V tablets'. English, two voices.", [('2026-12-29-032747-api-live', ['N-1', 'N-2'])], None),
    ('F32', 'Ringed digits are silent', 'High', "'Press ① for loans' is said as 'Press for loans', 'Take ❷ tablets now' as 'Take tablets now'. English, repeated.", [('2026-12-29-031415-api-live', ['N-16']), ('2026-12-29-030210-api-live', ['N-5'])], None),
    ('F33', '⅓, ⅔ and ⅛ are silent and 1⁄2 is said as one two', 'Critical', "'Take ⅓ tablet' is said as 'Take tablet', 'Take 1⁄2 tablet' as 'Take one two tablet'. Extends F16. ⅓ is silent in all 11 languages; ⅔, ⅛ and 1⁄2 were tried in English only.", [('2026-12-29-032747-api-live', ['N-9', 'N-12']), ('2026-12-29-034818-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11'])], None),
    ('F34', '5 g is said as the letter G', 'High', "'2 g' of a medicine is said as 'two G', as in 5G. Ten Indian languages and sometimes English; two voices in en, hi, te, bn, mr. '5 mg' is correct.", [('2026-12-29-031418-api-live', ['N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9']), ('2026-12-29-030843-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11'])], None),
    ('F35', 'A date with a two-digit year is not said as a date', 'High', "'12/03/26' is said as 'twelve by zero three by twenty six' and '5.1.26' as 'five point one point two six'. All 11 languages. '12/03/2026' is correct.", [('2026-12-29-032750-api-live', ['N-30', 'N-31', 'N-32', 'N-33', 'N-34', 'N-35', 'N-36', 'N-37']), ('2026-12-29-032109-api-live', ['N-14', 'N-15', 'N-16', 'N-17', 'N-18'])], None),
    ('F36', 'A full hour with a local ending is said as ten zero', 'High', "Bengali '10:00টায়', Telugu '10:00కి', Kannada, Malayalam and Marathi say the zero minutes as 'zero'. Two voices.", [('2026-12-29-032109-api-live', ['N-19', 'N-20', 'N-21', 'N-22', 'N-23'])], None),
    ('F37', '30s is said as three zeros', 'High', "'Hold your breath for 30s' is said as 'for three zeros', '5m 20s' as 'five M two zeros', 'in her 20s' as 'in her two zeros'. English, two voices, repeated.", [('2026-12-29-031418-api-live', ['N-10']), ('2026-12-29-032109-api-live', ['N-25']), ('2026-12-29-025747-api-live', ['N-11']), ('2026-12-29-030843-api-live', ['N-22'])], None),
    ('F38', 'Short weekdays become other words', 'High', "Hindi 'Thu को आइए' is heard as 'थूको आइए' (spit). Wed, Tue and Sat are also said as made-up words or as another word, in en, hi, ta, te, bn.", [('2026-12-29-032109-api-live', ['N-1', 'N-2']), ('2026-12-29-031418-api-live', ['N-13']), ('2026-12-29-030843-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16'])], None),
    ('F39', 'Signs for about, degrees and others are silent', 'High', "'~10 ml' and '≈500' lose 'about', '90°' and '102°' lose 'degrees', '5‰', full-width '15％', '₨500', '§', 'Ⅻ' and '5′6″' lose the sign. '102 डिग्री' and '15%' are correct.", [('2026-12-29-032109-api-live', ['N-3', 'N-4', 'N-7', 'N-8', 'N-9', 'N-10']), ('2026-12-29-032207-api-live', ['N-21']), ('2026-12-29-030846-api-live', ['N-23', 'N-24', 'N-25', 'N-26'])], None),
    ('F40', 'NOT in capitals is spelled out in Hindi', 'High', "'यह पानी NOT safe है' is said as 'N O T safe'. NO is spelled too. Two voices, repeated.", [('2026-12-29-032109-api-live', ['N-27']), ('2026-12-29-030846-api-live', ['N-27'])], None),
    ('F41', 'First, second and fourth written with a digit are wrong', 'High', "Hindi '1ली किस्त' is said as 'एकली', Marathi '1ला' as 'एकला' (alone), Bengali '1ম' as 'একম'. Also gu and pa. Two voices.", [('2026-12-29-031418-api-live', ['N-21', 'N-22', 'N-23', 'N-24', 'N-25'])], None),
    ('F42', '₹2L and ₹3Cr are said without lakh and crore', 'High', "'Pay ₹2L' is said as 'two rupees L' in en, hi, ta, te, bn; '₹20Cr' as 'twenty rupees C R' in English.", [('2026-12-29-032207-api-live', ['N-10', 'N-11', 'N-12', 'N-13', 'N-14']), ('2026-12-29-031418-api-live', ['N-15'])], None),
    ('F43', 'A slash is said as by', 'Medium', "'yes/no' is 'yes by no', 'w/o food' is 'W by O food', '500/-' is 'five hundred by', 'S/O Mohan' is 'S by O Mohan', 'mg/dL' is 'milligram by D L'.", [('2026-12-29-032109-api-live', ['N-5']), ('2026-12-29-031418-api-live', ['N-11']), ('2026-12-29-032207-api-live', ['N-10', 'N-11', 'N-12', 'N-13', 'N-14', 'N-23', 'N-24']), ('2026-12-29-030843-api-live', ['N-24', 'N-25'])], None),
    ('F44', 'Sizes such as 10x12 are said digit by digit', 'Medium', "'10x12 ft' is said as 'one zero x one two ft', '24x7' in Hindi as 'two four x seven'. en, hi, ta, bn.", [('2026-12-29-031418-api-live', ['N-27']), ('2026-12-29-032109-api-live', ['N-26']), ('2026-12-29-030846-api-live', ['N-20', 'N-21', 'N-22'])], None),
    ('F45', 'Leftovers of web text are read out', 'Medium', "'Pay &#8377;500' is said as 'Pay and hashtag eight three seven seven five hundred'. Two voices, repeated.", [('2026-12-29-031418-api-live', ['N-14']), ('2026-12-29-030210-api-live', ['N-9'])], None),
    ('F46', 'Short forms in names and addresses are said wrong', 'Medium', "'Hill Dr.' is said as 'Hill Doctor' and 'I. M. Singh' as 'I am Singh'. Park St. changes between Saint and Street.", [('2026-12-29-031418-api-live', ['N-12', 'N-26'])], None),
    ('F47', 'A dose that starts with a point is said ten times too large: .5 mg is five mg', 'Critical', "'.5 mg' is said as 'five milligrams' and '.25 ml' as 'twenty five millilitres'. All 11 languages, two voices (Tamil: one voice). In 3 of 114 clips Sarvam gave a general warning about sound quality, never about the dose. '0.5 mg' is correct in every clip. The Indian languages lose the point almost every time; English sometimes says 'dot five'. Rates and distances too: 'rose .5%' is 'five percent', 'walk .5 km' is 'five kilometer'.", [('2026-12-29-033708-api-live', ['N-1', 'N-2', 'N-3', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31', 'N-32', 'N-33', 'N-34', 'N-22']), ('2026-12-29-034309-api-live', ['N-1', 'N-2', 'N-3']), ('2026-12-29-034818-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11'])], None),
    ('F48', 'A comma used as the point makes the dose ten times larger: 1,5 mg is fifteen mg', 'Critical', "'Take 1,5 mg' is said as 'fifteen milligram', '0,5 mg' as 'five milligram' and '2,5 ml' as 'twenty five milliliter'. '1,5' in all 11 languages; en and hi with two voices, repeated.", [('2026-12-29-034309-api-live', ['N-4', 'N-5']), ('2026-12-29-034818-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11'])], None),
    ('F49', 'A large amount with a space is cut in two: 10 000 is ten zero', 'Critical', "'Pay 10 000 rupees' is said as 'Pay ten zero rupees', '1 500' as 'one five hundred', '₹10, 000' as 'ten rupees zero zero zero'. All 11 languages, two voices (Hindi and Tamil: one voice). '10,000' is correct.", [('2026-12-29-033708-api-live', ['N-15']), ('2026-12-29-034309-api-live', ['N-7', 'N-8', 'N-9', 'N-10', 'N-11', 'N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17']), ('2026-12-29-034818-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17', 'N-18', 'N-19'])], None),
    ('F50', 'Cr and Dr in a passbook are said as crore and Doctor', 'High', "'Balance: ₹900 Cr.' (credit) is said as 'nine hundred crore rupees' and '₹500 Dr.' (debit) as 'five hundred rupees Doctor'. English with two voices and Hindi, repeated. Cr can also mean crore, so the text is unclear. In 2 of 10 clips Sarvam gave a general warning about sound quality.", [('2026-12-29-034818-api-live', ['N-20', 'N-21'])], None),
    ('F51', 'A space next to the point removes it', 'High', "'Take 1 .5 mg' is said as 'one five milligram' and '2. 5 mg' as 'two five milligram'. English, two voices, repeated. '0 .5 mg' is right in most clips.", [('2026-12-29-034309-api-live', ['N-6'])], None),
    ('F52', '1 1/2 is said as one one by two', 'High', "'Take 1 1/2 tablets' is said as 'one one by two tablets', which sounds like eleven by two. en, hi, ta, te, bn, mr; two voices in English.", [('2026-12-29-033708-api-live', ['N-4', 'N-5']), ('2026-12-29-034309-api-live', ['N-19', 'N-20', 'N-21', 'N-22', 'N-23'])], None),
    ('F53', 'Many exclamation or question marks add made-up sounds', 'Medium', "'STOP!!! Do not go' is heard as 'S T E S Do not go' and Tamil 'நில்!!!' as 'நில்லிரி'. English with two voices and Tamil, repeated; Hindi in some clips. One mark is fine.", [('2026-12-29-033708-api-live', ['N-21']), ('2026-12-29-034309-api-live', ['N-24', 'N-25'])], None),
    ('F54', 'SMS spelling dnt is spelled out, so the not is lost', 'Medium', "'Dnt pay him' is said as 'D N T pay him' and 'U r nt selected' as 'U R N T selected'. English, two voices, repeated.", [('2026-12-29-033708-api-live', ['N-10'])], None),
    ('F55', 'Dates as banks type them are spelled out', 'Medium', "'05Jan26' is said as 'zero five J A N two six'. English, two voices.", [('2026-12-29-033708-api-live', ['N-9'])], None),
    ('F56', 'Opening hours lose the to, and Mon-Fri becomes other words', 'Medium', "'9am-5pm' is said as 'nine a m five p m', 'Mon-Fri' as 'Mon Fry' and in Hindi as 'मोन फ्री', 'Jan-Mar' as 'जान मार'. Two voices.", [('2026-12-29-033708-api-live', ['N-16', 'N-17'])], None),
    ('F57', 'ug is not said as micrograms', 'High', "'5 ug' is said as a made-up word ('agg', 'उक') and '50ug' as 'five zero U G'. English with two voices, and Hindi.", [('2026-12-29-034818-api-live', ['N-23', 'N-24'])], None),
    ('F58', 'A count after a month becomes a date: In March 20,500 people died is said as twentieth March, five hundred people', 'Critical',
     "'In March 20 people died here' is said as 'In twentieth March people died here', 'In May 10,000 cases' as 'tenth May zero zero zero cases', 'In May 5,00,000 votes' as 'fifth May, zero votes', 'In June 3.5 inches' as 'third June dot five inches'. Ordinary, correct text, no warning. English, Hindi, Bengali, Marathi, Gujarati, Punjabi and Odia, two voices each. Tamil, Telugu, Kannada and Malayalam are right. A comma after the month, a rupee sign, or a count above 31 is right.",
     [('2026-12-29-093818-api-live', ['N-1', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8']), ('2026-12-29-094700-api-live', ['N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9']), ('2026-12-29-140656-api-live', ['N-22', 'N-23', 'N-24', 'N-25', 'N-26', 'N-27', 'N-28']), ('2026-12-29-141706-api-live', ['N-15', 'N-16', 'N-17', 'N-18', 'N-19', 'N-20', 'N-21', 'N-22', 'N-23', 'N-24'])], None),
    ('F59', 'The verbs may and march next to a number become a date: 12 may die is twelfth May die', 'Critical',
     "'Of the 40 hurt, 12 may die' is said as 'twelveth May die', 'Only 3 may enter the ward' as 'Only third may enter', 'They march 10 km a day' as 'The tenth March K M a day'. English, two voices.",
     [('2026-12-29-093226-api-live', ['N-9']), ('2026-12-29-093818-api-live', ['N-2']), ('2026-12-29-094700-api-live', ['N-1'])], None),
    ('F60', 'A price range spells out R U P E E S and reads the second price digit by digit', 'Critical',
     "'Rent is ₹8,000-12,000' is said as 'eight thousand R U P E E S one two zero zero zero', '₹10-12 lakh' as 'ten R U P E E S one two lakh', '$10-20' as 'ten U S D O L L A R S two zero'. '₹500-₹2000' loses the 'to'. All 11 languages, two voices (Tamil: one voice), repeated. Bengali with টাকা after the range says the second price right. '₹500 to 800' is right.",
     [('2026-12-29-093818-api-live', ['N-37']), ('2026-12-29-094700-api-live', ['N-18', 'N-19', 'N-20', 'N-21', 'N-22', 'N-23', 'N-24']), ('2026-12-29-140656-api-live', ['N-12', 'N-13', 'N-14', 'N-15', 'N-17', 'N-18']), ('2026-12-29-141706-api-live', ['N-35', 'N-36', 'N-37', 'N-38', 'N-39', 'N-40', 'N-41', 'N-42', 'N-43', 'N-44']), ('2026-12-29-142514-api-live', ['N-17'])], None),
    ('F61', 'A vaccine range 2°C-8°C spells out C E L S I U S and the 8 is unclear', 'Critical',
     "'Store the vaccine at 2°C-8°C' is said as 'two degree C E L S I U S H C'. In some clips the 8 is heard as 'eight C', in others as H, A or not at all. '180°C-200°C' is 'one hundred and eighty degree C E L S I U S two zero zero'. All 11 languages, two voices in each. '2°C to 8°C' is right; with a long dash both numbers are said but the 'to' is lost.",
     [('2026-12-29-141706-api-live', ['N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31']), ('2026-12-29-142514-api-live', ['N-1', 'N-2', 'N-3', 'N-4', 'N-5', 'N-6', 'N-7', 'N-8', 'N-9', 'N-10', 'N-11', 'N-12'])], None),
    ('F62', 'A percent range is said with minus: 40%-60% is forty percent minus sixty percent', 'High',
     "'Humidity must be 40%-60%' and '5%-10%' are said with 'minus' in all 11 languages (English with two voices, the others with one). '5-10%' and '5% to 10%' are right.",
     [('2026-12-29-140656-api-live', ['N-9']), ('2026-12-29-141706-api-live', ['N-25', 'N-26', 'N-27', 'N-28', 'N-29', 'N-30', 'N-31']), ('2026-12-29-142514-api-live', ['N-13', 'N-14', 'N-15', 'N-16', 'N-17'])], None),
    ('F63', 'Initials after a number are said as units: 2021 CM Stalin is centimeter Stalin', 'High',
     "'In 2021 CM Stalin took office' is said as 'Centimeter Stalin', 'In 2007 KG Balakrishnan' as 'kilogram Balakrishnan', 'In 2019 ML Khattar' as 'Milliliter Khattar', '3 HR managers' as 'three hour managers', '5 HP laptops' as 'horsepower', 'MM Naravane' as 'millimeter', '10 ML models' as 'ten milliliter models'. CM or HR also in hi, ta, te, bn, mr, kn, gu. Two voices. TB, KL, MS, PM, GB, DB, CC, AC and PV are right. Extends F4.",
     [('2026-12-29-140656-api-live', ['N-1', 'N-2', 'N-4', 'N-5']), ('2026-12-29-141706-api-live', ['N-1', 'N-2']), ('2026-12-29-142514-api-live', ['N-18', 'N-19', 'N-21', 'N-22', 'N-23', 'N-24', 'N-25', 'N-26', 'N-27'])], None),
    ('F64', '5 MV is said as five millivolt', 'High',
     'MV (megavolt) and MA (megaampere) are said as milli, an error of a billion times. MV: English with two voices, and hi, ta, te, bn, kn, mr with one, repeated. MA: English only. MPa, MHz and kPa are right.',
     [('2026-12-29-093226-api-live', ['N-12']), ('2026-12-29-093818-api-live', ['N-9', 'N-10', 'N-12', 'N-13', 'N-14', 'N-15', 'N-16', 'N-17'])], None),
    ('F65', 'A date range spells out the day: 20-25 March is two zero T W E N T Y fifth March', 'High',
     "'The office is shut 20-25 March' is said as 'two zero T W E N T Y fifth March', '10-12 June 2026' as 'one zero T W E L F T H June', 'March 5-8' as 'fifth M A R C H eight'. English, two voices, repeated. '20 to 25 March' is right.",
     [('2026-12-29-140656-api-live', ['N-8']), ('2026-12-29-141706-api-live', ['N-32', 'N-33'])], None),
    ('F66', 'A dose range is said digit by digit: 5-10 mg is five one zero m g', 'Critical',
     "'Take 5-10 mg at night' is said as 'five one zero mg', which sounds like five hundred ten. '5mg-10mg' is 'five m g one zero m g' and '10-15 min' is 'one zero one five min'. English with two voices, and Hindi. Extends F23 to doses and units.",
     [('2026-12-29-140656-api-live', ['N-7', 'N-9', 'N-11'])], None),
    ('F67', 'Exp on a medicine pack is said as other letters', 'High',
     "'Exp: 05/2026' is said as 'X P zero five by twenty twenty six', and 'EXP 03/26' as 'E I R N T', 'A I R' or 'S I D'. English with two voices, and hi, ta, te. The wrong letters could be the transcriber, so listen.",
     [('2026-12-29-093818-api-live', ['N-29']), ('2026-12-29-094700-api-live', ['N-25', 'N-26', 'N-27', 'N-28'])], None),
    ('F68', "Marathi 10 वा. (10 o'clock) is said as tenth", 'High',
     "'सभा सकाळी 10 वा.' is said as 'दहावा' (tenth) or 'दहा वा', not 'दहा वाजता'. 'दु. 4 वा.' becomes 'दोन चारवा'. This is the usual way to write a time in Marathi notices. Two voices, repeated.",
     [('2026-12-29-093226-api-live', ['N-21']), ('2026-12-29-093818-api-live', ['N-18', 'N-19'])], None),
    ('F69', 'Short forms in local script are said as made-up sounds', 'Medium',
     "Tamil '500 மி.கி.' (mg) is heard as 'மிக்கி', 'மு.ப.' (morning) as 'மூபா'; Telugu '9 గం.' (o'clock) as 'గమ్'; Kannada '9 ಗಂ.' as 'ಗನ್'; Bengali '5 মিঃলিঃ' (ml) as made-up words. One voice.",
     [('2026-12-29-093226-api-live', ['N-20']), ('2026-12-29-093818-api-live', ['N-20', 'N-21', 'N-22', 'N-23', 'N-24', 'N-26'])], None),
    ('F70', 'Bengali মিঃ (Mr) is heard as Miss, and মোঃ as another word (listen to confirm)', 'Medium',
     "'মিঃ দাস' is heard as 'মিস দাস' and 'মোঃ করিম' as 'ওমো করিম'. Two voices. 'ডাঃ সেন' is right, 'ডা: সেন' is not.",
     [('2026-12-29-093226-api-live', ['N-18']), ('2026-12-29-093818-api-live', ['N-25'])], None),
    ('F71', 'A time typed as 5.30 is said as five point three zero', 'Medium',
     "'Come at 5.30 pm' and the same in all 11 languages is said as a decimal. This is a very common way to type a time in India. '5:30' is right. One voice.",
     [('2026-12-29-093226-api-live', ['N-14', 'N-15']), ('2026-12-29-094700-api-live', ['N-29', 'N-30', 'N-31', 'N-32', 'N-33', 'N-34', 'N-35', 'N-36', 'N-37'])], None),
    ('F72', "5:30 with the local word for o'clock says o'clock twice", 'Medium',
     "Tamil '5:30 மணிக்கு' is said as 'ஐந்து மணி முப்பது நிமிடம் மணிக்கு'. The same in te, bn, mr, gu, kn, ml, pa and od. Hindi is right. One voice.",
     [('2026-12-29-094700-api-live', ['N-29', 'N-30', 'N-31', 'N-32', 'N-33', 'N-34', 'N-35', 'N-36', 'N-37'])], None),
    ('F73', 'A count of ten digits is said digit by digit', 'High',
     "'India has 1428000000 people' is said as 'one four two eight zero zero ...', like a phone number. The same number with rupees is right. English, one voice, three sentences.",
     [('2026-12-29-094700-api-live', ['N-17']), ('2026-12-29-140656-api-live', ['N-30'])], None),
    ('F74', '$3bn is said as three US dollars B N', 'High',
     "The word billion is lost. 'US$50' is said as 'U S fifty US dollars'. English, one voice, repeated. '$5M' and '₹20 crore' are right.",
     [('2026-12-29-093226-api-live', ['N-33']), ('2026-12-29-093818-api-live', ['N-37'])], None),
    ('F75', 'Re. 1 and 1 st are said as loose letters', 'Medium',
     "'Pay Re. 1' is heard as 'P E A R one', '1 st January' as 'one cent january', '2 nd floor' as 'two N D'. English, one voice, one clip each.",
     [('2026-12-29-093226-api-live', ['N-29']), ('2026-12-29-093818-api-live', ['N-31'])], None),
]


def steps_of(check):
    """One run of a check: its requests in order, each clip with what was heard. Clean-up of the check before is left out."""
    heard = {e.get("clip"): (e.get("response") or {}).get("text") for e in check["evidence"] if e["op"] == "listen"}
    out = []
    for entry in check["evidence"]:
        if entry["op"] in ("listen", "dict_delete") or (entry.get("run") or 1) != 1:
            continue
        step = {key: entry[key] for key in ("op", "account", "request", "response") if key in entry}
        if entry.get("clip"):
            step["clip"], step["heard"] = entry["clip"], heard.get(entry["clip"])
        out.append(step)
    return out


def unpack():
    for packed in sorted(HERE.glob("F*/clips*.json")):
        folder = CLIPS / packed.parent.name / "clips"
        folder.mkdir(parents=True, exist_ok=True)
        for name, data in json.loads(packed.read_text(encoding="utf8")).items():
            (folder / Path(name).name).write_bytes(b64decode(data))
        print(folder)


def main():
    report = ["# Bulbul v4 Pro findings (private: goes to Sarvam first)", "", "Replay: `python private/findings/replay.py F1` (needs SARVAM_API_KEY; costs money).", ""]
    for ident, title, severity, what, name, checks in FINDINGS:
        sources = name if checks is None else [(name, checks)]
        loaded, runs_used = [], []
        for source, wanted in sources:
            run = json.loads((RUNS / source / "run.json").read_text(encoding="utf8"))
            found = {e["id"]: e for e in run["events"] if e["kind"] == "check"}
            specs = {c["id"]: c.get("spec") or {} for e in run["events"] if e["kind"] == "checks" for c in e["checks"]}
            runs_used.append(f"`{run['id']}` ({source})")
            loaded += [(source, check_id, found[check_id], specs.get(check_id)) for check_id in wanted]
        folder = HERE / ident
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        kept, sounds = [], {}
        report += [f"## {ident}. {title}", "", f"**Severity: {severity}.** {what}", "", f"Source runs: {', '.join(runs_used)}. Every request and reply: [{ident}/evidence.json]({ident}/evidence.json). Audio: run `build.py --unpack` first.", "",
                   "| Check | Language | Sent | Dictionary | Heard | Clip |", "|---|---|---|---|---|---|"]
        for source, check_id, check, spec in loaded:
            prefix = f"{source[11:17]}-" if checks is None else ""
            steps = steps_of(check)
            words = {}
            for step in steps:
                if step["op"] == "dict_create":
                    words[(step["response"].get("body") or {}).get("dictionary_id")] = step["request"]["args"][0]
                if "clip" not in step:
                    continue
                data = b64encode((RUNS / source / "clips" / step["clip"]).read_bytes()).decode()
                step["clip"] = prefix + step["clip"]
                sounds[step["clip"]] = data
                body = step["request"]
                used = words.get(body.get("dict_id"), {}).get(body["language_code"], {})
                cell = lambda text: str(text).replace("|", "\\|").replace("\n", " ")
                report.append(f"| {check_id} | {body['language_code']} | {cell(body['text'])} | {cell(', '.join(f'{k} → {v}' for k, v in used.items())) or 'none'} "
                              f"| {cell(step['heard'])} | [{step['clip']}](../../out/findings/{ident}/clips/{step['clip']}) |")
            kept.append({"check": check_id, "title": check.get("title"), "spec": spec, "steps": steps})
        (folder / "evidence.json").write_text(json.dumps({"finding": ident, "title": title, "runs": runs_used, "checks": kept}, ensure_ascii=False, indent=1), encoding="utf8")
        parts, size = [{}], 0
        for clip, data in sounds.items():      # the team dataset refuses a large file, so the audio is split
            if size + len(data) > 5_000_000 and parts[-1]:
                parts.append({})
                size = 0
            parts[-1][clip], size = data, size + len(data)
        for number, part in enumerate(parts, 1):
            (folder / (f"clips-{number}.json" if len(parts) > 1 else "clips.json")).write_text(json.dumps(part), encoding="utf8")
        report.append("")
    report += ["## Not confirmed: listen before reporting", "",
               "- Marathi email `meena.s-24@example.com` was heard garbled (run " + TYPING.replace("111143", "110154") + ", api-82.wav).",
               "- Hindi and Punjabi `ravi.k_07@okaxis` lost the letter i (same run, api-11.wav and api-91.wav).",
               "- A Hindi voice reading Kannada garbled the word for seven (same run, api-68.wav).",
               "- English `Pay to <UPI ID>` was spelled `P A two` (run " + TYPING + ").", "",
               "## Held in all 11 languages", "", "mulaw and alaw at 8 kHz, three voices each, longer of two overlapping entries, 100-entry and 10-dictionary limits (English).", "",
               "Caveat: transcripts are Saaras STT. Listen to a clip before quoting it."]
    (HERE / "FINDINGS.md").write_text("\n".join(report) + "\n", encoding="utf8")
    unpack()


if __name__ == "__main__":
    unpack() if "--unpack" in sys.argv else main()
