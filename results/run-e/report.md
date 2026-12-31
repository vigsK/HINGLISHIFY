# Run E beside run C: validation, shortened spellings and chat messages

Printed by the Kaggle run on 31 December 2026. jiwer counted the errors for CER and WER.

## val, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | run-c-final | 48.8 (44.4 to 53.2) | 18.7 (16.6 to 20.9) | - |
| r2n word (500) | run-e-beam | 38.0 (34.0 to 42.0) | 21.1 (19.0 to 23.3) | - |
| r2n word (500) | run-e-final | 46.8 (42.6 to 51.0) | 18.0 (16.0 to 20.2) | - |
| r2n word (500) | run-e | 36.4 (32.4 to 40.6) | 21.7 (19.5 to 23.7) | - |
| n2r word (500) | run-c-final | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-e-beam | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e-final | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| r2n sent (508) | run-c-final | 16.9 (13.8 to 20.1) | 9.3 (8.5 to 10.1) | 17.9 (16.9 to 19.1) |
| r2n sent (508) | run-e-beam | 18.1 (14.8 to 21.3) | 9.0 (8.2 to 9.9) | 17.1 (15.9 to 18.3) |
| r2n sent (508) | run-e-final | 18.1 (14.8 to 21.3) | 9.0 (8.2 to 9.9) | 17.1 (15.9 to 18.3) |
| r2n sent (508) | run-e | 18.1 (14.8 to 21.3) | 9.0 (8.2 to 9.9) | 17.1 (15.9 to 18.3) |
| n2r sent (508) | run-c-final | 7.9 (5.5 to 10.4) | 8.1 (7.7 to 8.5) | 27.8 (26.7 to 29.0) |
| n2r sent (508) | run-e-beam | 8.1 (5.9 to 10.4) | 8.1 (7.6 to 8.5) | 27.9 (26.8 to 29.1) |
| n2r sent (508) | run-e-final | 8.1 (5.9 to 10.4) | 8.1 (7.6 to 8.5) | 27.9 (26.8 to 29.1) |
| n2r sent (508) | run-e | 8.1 (5.9 to 10.4) | 8.1 (7.6 to 8.5) | 27.9 (26.8 to 29.1) |
| r2n unseen word (393) | run-c-final | 43.3 (38.2 to 48.1) | 20.8 (18.3 to 23.4) | - |
| r2n unseen word (393) | run-e-beam | 32.8 (28.5 to 37.4) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | run-e-final | 41.5 (36.6 to 46.6) | 19.9 (17.6 to 22.4) | - |
| r2n unseen word (393) | run-e | 31.8 (27.5 to 36.4) | 23.3 (20.9 to 25.7) | - |
| n2r unseen word (412) | run-c-final | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-e-beam | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e-final | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |

## val, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n word (500) | run-c-final | 48.8 (44.4 to 53.2) | 18.7 (16.6 to 20.9) | - |
| r2n word (500) | run-e-beam | 38.0 (34.0 to 42.0) | 21.1 (19.0 to 23.3) | - |
| r2n word (500) | run-e-final | 46.8 (42.6 to 51.0) | 18.0 (16.0 to 20.2) | - |
| r2n word (500) | run-e | 36.4 (32.4 to 40.6) | 21.7 (19.5 to 23.7) | - |
| n2r word (500) | run-c-final | 66.4 (62.0 to 70.4) | 8.7 (7.4 to 10.2) | - |
| n2r word (500) | run-e-beam | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e-final | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| n2r word (500) | run-e | 67.8 (63.6 to 72.0) | 8.4 (7.2 to 9.8) | - |
| r2n sent (508) | run-c-final | 16.3 (13.2 to 19.5) | 9.2 (8.5 to 10.0) | 18.4 (17.3 to 19.6) |
| r2n sent (508) | run-e-beam | 17.3 (14.2 to 20.5) | 8.9 (8.2 to 9.9) | 17.5 (16.3 to 18.9) |
| r2n sent (508) | run-e-final | 17.3 (14.2 to 20.5) | 8.9 (8.2 to 9.9) | 17.5 (16.3 to 18.9) |
| r2n sent (508) | run-e | 17.3 (14.2 to 20.5) | 8.9 (8.2 to 9.9) | 17.5 (16.3 to 18.9) |
| n2r sent (508) | run-c-final | 7.7 (5.3 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.1 to 29.4) |
| n2r sent (508) | run-e-beam | 7.9 (5.7 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.0 to 29.4) |
| n2r sent (508) | run-e-final | 7.9 (5.7 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.0 to 29.4) |
| n2r sent (508) | run-e | 7.9 (5.7 to 10.2) | 8.0 (7.6 to 8.4) | 28.2 (27.0 to 29.4) |
| r2n unseen word (393) | run-c-final | 43.3 (38.2 to 48.1) | 20.8 (18.3 to 23.4) | - |
| r2n unseen word (393) | run-e-beam | 32.8 (28.5 to 37.4) | 23.2 (20.8 to 25.7) | - |
| r2n unseen word (393) | run-e-final | 41.5 (36.6 to 46.6) | 19.9 (17.6 to 22.4) | - |
| r2n unseen word (393) | run-e | 31.8 (27.5 to 36.4) | 23.3 (20.9 to 25.7) | - |
| n2r unseen word (412) | run-c-final | 65.5 (61.2 to 70.4) | 8.7 (7.3 to 10.0) | - |
| n2r unseen word (412) | run-e-beam | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e-final | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |
| n2r unseen word (412) | run-e | 66.5 (61.9 to 70.9) | 8.5 (7.2 to 10.0) | - |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | run-c-final | 23.9 (20.3 to 27.6) |
| r2n unseen words (595) inside sentences | run-e-beam | 23.2 (19.7 to 26.7) |
| r2n unseen words (595) inside sentences | run-e-final | 23.2 (19.7 to 26.7) |
| r2n unseen words (595) inside sentences | run-e | 23.2 (19.7 to 26.7) |
| n2r unseen words (573) inside sentences | run-c-final | 34.2 (30.5 to 38.2) |
| n2r unseen words (573) inside sentences | run-e-beam | 34.4 (30.8 to 38.3) |
| n2r unseen words (573) inside sentences | run-e-final | 34.4 (30.8 to 38.3) |
| n2r unseen words (573) inside sentences | run-e | 34.4 (30.8 to 38.3) |

## run-e-final minus run-c-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n word | exact | -4.6 to +0.8 |
| r2n word | cer | -2.2 to +0.9 |
| n2r word | exact | -1.4 to +4.2 |
| n2r word | cer | -1.2 to +0.5 |
| r2n sent | wer | -1.5 to -0.3 |
| r2n sent | cer | -0.8 to +0.2 |
| n2r sent | wer | -0.6 to +0.8 |
| n2r sent | cer | -0.4 to +0.3 |
| r2n unseen word | exact | -5.1 to +1.5 |
| r2n unseen word | cer | -2.8 to +0.9 |
| n2r unseen word | exact | -2.2 to +4.4 |
| n2r unseen word | cer | -1.0 to +0.7 |


## short, main view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | run-c-final | 9.3 (6.9 to 12.0) | 16.3 (14.2 to 19.8) | 28.1 (25.9 to 31.0) |
| r2n sent (508) | run-e | 13.8 (10.6 to 16.7) | 11.3 (10.4 to 12.5) | 20.6 (19.4 to 22.0) |

## short, strict view (%, with 95% interval)

| Group | Model | Exact | CER | WER |
|---|---|---|---|---|
| r2n sent (508) | run-c-final | 8.9 (6.5 to 11.4) | 16.2 (14.1 to 19.7) | 28.6 (26.4 to 31.6) |
| r2n sent (508) | run-e | 13.0 (10.2 to 15.9) | 11.2 (10.3 to 12.4) | 20.9 (19.7 to 22.4) |

## Unseen words inside sentences, percent right (95% interval)

| Group | Model | Right |
|---|---|---|
| r2n unseen words (595) inside sentences | run-c-final | 21.3 (17.9 to 24.9) |
| r2n unseen words (595) inside sentences | run-e | 21.2 (17.9 to 24.5) |

## run-e minus run-c-final, main view (an interval that includes 0 is not a clear difference)

| Group | Metric | 95% interval |
|---|---|---|
| r2n sent | wer | -10.2 to -5.4 |
| r2n sent | cer | -8.3 to -2.8 |

## Chat messages, Roman to Hindi (30)

| Version | Fully right | WER | CER |
|---|---|---|---|
| As typed | 7 of 30 | 21.8 | 10.5 |
| Clean spelling | 15 of 30 | 9.9 | 4.7 |

## Words right

| Words | In the typed version | Same words, clean spelling |
|---|---|---|
| Shortened when typed | 65 of 84 | 82 of 84 |
| Typed normally | 89 of 106 | 89 of 106 |

## By type of message

| Type | Messages | WER as typed | WER clean |
|---|---|---|---|
| short forms | 10 | 15.3 | 5.1 |
| English mixed in | 10 | 20.0 | 12.3 |
| slang | 6 | 36.6 | 14.6 |
| numbers and plans | 4 | 18.9 | 8.1 |

## What went wrong

| Result | Messages |
|---|---|
| both wrong | 15 |
| only clean right | 8 |
| both right | 7 |

## Every message

| # | As typed | Correct Hindi | Answer to typed | Answer to clean | Result |
|---|---|---|---|---|---|
| 1 | kl mil rhe h kya bro, 5 bje? | कल मिल रहे हैं क्या ब्रो, 5 बजे? | कल मिल रहे हैं क्या ब्रो, 5 बचे? | कल मिल रहे हैं क्या ब्रो, 5 बजे? | only clean right |
| 2 | kha h tu? | कहाँ है तू? | खा है तू? | कहाँ है तू? | only clean right |
| 3 | khana kha liya kya | खाना खा लिया क्या? | खाना खा लिया क्या | खाना खा लिया क्या? | both right |
| 4 | nhi yr, abhi ghr pe hu | नहीं यार, अभी घर पे हूँ | नहीं यार, अभी घर पे हु | नहीं यार, अभी घर पे हूँ | only clean right |
| 5 | kya kr rha h | क्या कर रहा है? | क्या कर रहा है | क्या कर रहा है? | both right |
| 6 | mujhe ni pta yr | मुझे नहीं पता यार | मुझे नहीं पता ये | मुझे नहीं पता यार | only clean right |
| 7 | mummy bula rhi h, bad me bat krta hu | मम्मी बुला रही है, बाद में बात करता हूँ | ममी बुला रही है, बाद में बात करता हु | ममी बुला रही है, बाद में बात करता हूं | both wrong |
| 8 | jldi aa, sb wait kr rhe h | जल्दी आ, सब वेट कर रहे हैं | जल्दी आ, सब वेत कर रहे हैं | जल्दी आ, सब वेट कर रहे हैं | only clean right |
| 9 | bht dino bad dikha tu, kaisa h | बहुत दिनों बाद दिखा तू, कैसा है? | बहुत दिनों बाद देखा तू, कैसा है | बहुत दिनों बाद देखा तू, कैसा है? | both wrong |
| 10 | barish ho rhi h, chata le jana | बारिश हो रही है, छाता ले जाना | बारिश हो रही है, चटा ले जाना | बारिश हो रही है, छटा ले जाना | both wrong |
| 11 | thoda late ho jaunga, traffic bht h | थोड़ा लेट हो जाऊँगा, ट्रैफिक बहुत है | थोड़ा लेट हो जाएगा, ट्रैफ़िक बहुत है | थोड़ा लेट हो जाएगा, ट्रैफ़िक बहुत है | both wrong |
| 12 | ok done, subah call krna | ओके डन, सुबह कॉल करना | ओक डूना, सुबह कॉल करना | ओक डाउन, सुबह कॉल करना | both wrong |
| 13 | assignment submit kr diya? | असाइनमेंट सबमिट कर दिया? | असाइनमेंट सबमिट कर दिया? | असाइनमेंट सबमिट कर दिया? | both right |
| 14 | aaj office nhi aa rha, tabiyat thik nhi h | आज ऑफिस नहीं आ रहा, तबीयत ठीक नहीं है | आज ऑफिस नहीं आ रहा, तबीयत ठीक नहीं है | आज ऑफिस नहीं आ रहा, तबीयत ठीक नहीं है | both right |
| 15 | exam kaisa gya? | एग्जाम कैसा गया? | एक्जाम कैसा गया? | एक्जाम कैसा गया? | both wrong |
| 16 | wifi ka password kya h | वाईफाई का पासवर्ड क्या है? | वाईफाई का पासवर्ड क्या है | वाईफाई का पासवर्ड क्या है? | both right |
| 17 | kl se gym pakka, is bar serious hu | कल से जिम पक्का, इस बार सीरियस हूँ | कल से जिम पैक, इस बार серьез हैं | कल से जिम पैक, इस बार серьез हूं | both wrong |
| 18 | location bhej, mai nikl rha hu | लोकेशन भेज, मैं निकल रहा हूँ | लोकेशन भेज, कई निकल रहा हु | लोकेशन भेजें, मैं निकल रहा हूं | both wrong |
| 19 | sorry yr msg dekha hi nhi, phone silent pe tha | सॉरी यार मैसेज देखा ही नहीं, फोन साइलेंट पे था | सोरी एरर या msg देखा ही नहीं, फोन साइलेंट पे था | सोरी यार मैसेज देखा ही नहीं, फोन साइलेंट पे था | both wrong |
| 20 | rahul ne bola ki meeting cancel ho gyi | राहुल ने बोला कि मीटिंग कैंसिल हो गई | राहुल ने बोला कि मीटिंग कैंसिल हो गयी | राहुल ने बोला कि मीटिंग कैंसिल हो गयी | both right |
| 21 | mast movie thi yr, ek dum paisa vasool | मस्त मूवी थी यार, एकदम पैसा वसूल | मस्त मूवी थी यार, एक दुम पैसा वादा | मस्त मूवी थी यार, एकदम पैसा वादा | both wrong |
| 22 | pgl h kya tu, itna mehnga phone | पागल है क्या तू, इतना महँगा फोन | पगल हैं क्या तू, इतना मींगा फ़ोन | पागल है क्या तू, इतना मींगा फ़ोन | both wrong |
| 23 | chl thik h, gn | चल ठीक है, गुड नाइट | चाल ठीक है, नगर | चल ठीक है, गुड नाइट | only clean right |
| 24 | tension mt le, sb ho jyga | टेंशन मत ले, सब हो जाएगा | टेंशन मत ले, सब हो जायेगा | टेंशन मत ले, सब हो जायेगा | both right |
| 25 | hahaha sahi bola, same yhi hua mere sath | हाहाहा सही बोला, सेम यही हुआ मेरे साथ | हाहा हाहा सही बोला, ये वहीं हुआ मेरे साथ | हाहा! सच बोला, ये यही हुआ मेरे साथ | both wrong |
| 26 | happy bday bhai, party kb de rha h | हैप्पी बर्थडे भाई, पार्टी कब दे रहा है? | हाप्पी बर्थडे भाई, पार्टी कब डेरा रहा है | हाप्पी बर्थडे भाई, पार्टी कब दे रहा है? | both wrong |
| 27 | bhai 500 rs bhej de, kl wapas kr dunga | भाई 500 रुपये भेज दे, कल वापस कर दूँगा | भाई 500 रुपये भेज दे, कल वापस करूँगा | भाई 500 रुपये भेज दे, कल वापस करूँगा | both wrong |
| 28 | train 2 ghnte late h, station pe baitha hu | ट्रेन 2 घंटे लेट है, स्टेशन पे बैठा हूँ | ट्रेन 2 घंटे लेट है, स्टेशन पे बैठा हुआ | ट्रेन 2 घंटे लेट है, स्टेशन पे बैठा हूँ | only clean right |
| 29 | didi ki shadi feb me h, tum log zrur aana | दीदी की शादी फरवरी में है, तुम लोग ज़रूर आना | दीदी की शादीFeb में है, तुम लोग जोरूर आना | दीदी की शादी फरवरी में है, तुम लोग ज़रूर आना | only clean right |
| 30 | dudh aur bread lete aana, 1 packet kafi h | दूध और ब्रेड लेते आना, 1 पैकेट काफी है | दूध और ब्रेड लेटना आना, 1 पैकेट काफी है | दूध और ब्रेड लेटना आना, 1 पैकेट काफ़ी है | both wrong |

## Chat messages, Hindi to Roman (30)

| What counts as right | Messages fully right | WER |
|---|---|---|
| Any usual spelling | 21 of 30 | 6.3 |
| Only the first listed spelling | 12 of 30 | 16.0 |

## By type of message (any usual spelling)

| Type | Fully right | WER |
|---|---|---|
| everyday | 6 of 10 | 6.7 |
| English in Hindi letters | 8 of 10 | 5.4 |
| careless Hindi typing | 4 of 5 | 3.4 |
| emoji, digits and mixed script | 3 of 5 | 10.0 |

## Every message

| # | Hindi | Expected | Answer | Wrong words |
|---|---|---|---|---|
| 1 | कहाँ पहुँचा भाई? हम सब आ गए हैं | kahan pahuncha bhai? hum sab aa gaye hain | kahan pahuncha bhai? ham sab aa gaye hain | 0 |
| 2 | आज मूड नहीं है यार, कल चलते हैं | aaj mood nahi hai yaar, kal chalte hain | aaj mood nahi hai yaar, kal chalate hain | 1 |
| 3 | तूने उसको बताया क्या? | tune usko bataya kya? | tune usko bataya kya? | 0 |
| 4 | मैं घर पर हूँ, तू आजा | main ghar par hoon, tu aaja | main ghar par hai, tu aaja | 1 |
| 5 | इतनी देर क्यों लग रही है? | itni der kyon lag rahi hai? | itni der kyon lag rahi hai? | 0 |
| 6 | चाय पिएगा या कॉफी? | chai piega ya coffee? | chay pichaya ya coffee? | 1 |
| 7 | अच्छा सुन, एक काम था | achha sun, ek kaam tha | achcha sun, ek kaam tha | 0 |
| 8 | मुझे कुछ समझ नहीं आ रहा | mujhe kuch samajh nahi aa raha | mujhe kuch samajh nahi aa raha | 0 |
| 9 | नींद आ रही है, सुबह बात करते हैं | neend aa rahi hai, subah baat karte hain | nind aa rahi hai, subah baat karte hai | 1 |
| 10 | वो अभी तक आया नहीं | wo abhi tak aaya nahi | wo abhi tak aaya nahi | 0 |
| 11 | ऑफिस से निकलते ही फोन करता हूँ | office se nikalte hi phone karta hoon | office se nikalate hi phon karta hun | 2 |
| 12 | इंटरनेट बहुत स्लो चल रहा है | internet bahut slow chal raha hai | internet bahut slow chal raha hai | 0 |
| 13 | क्लास कैंसिल हो गई क्या? | class cancel ho gayi kya? | class cancel ho gai kya? | 0 |
| 14 | प्लीज़ मेरा चार्जर ले आना | please mera charger le aana | please mera charger le aana | 0 |
| 15 | लैपटॉप हैंग हो गया, रीस्टार्ट कर रहा हूँ | laptop hang ho gaya, restart kar raha hoon | laptop hang ho gaya, restart kar raha hu | 0 |
| 16 | वीकेंड पर मूवी देखने चलें? | weekend par movie dekhne chalein? | weekend par movie dekhne chalene? | 1 |
| 17 | स्क्रीनशॉट भेज दो ग्रुप में | screenshot bhej do group mein | screenshot bhej do group men | 0 |
| 18 | मैनेजर ने डेडलाइन बढ़ा दी | manager ne deadline badha di | manager ne deadline badha di | 0 |
| 19 | ऑनलाइन पेमेंट फेल हो गया | online payment fail ho gaya | online payment fail ho gaya | 0 |
| 20 | सॉरी ब्रो, अलार्म नहीं बजा | sorry bro, alarm nahi baja | sorry bro, alarm nahi baja | 0 |
| 21 | मे आ रहा हु, 5 मिनट रुक | main aa raha hoon, 5 minute ruk | me aa raha hu, 5 minute ruk | 0 |
| 22 | कहा हो तुम, फोन क्यो नही उठा रहे | kahan ho tum, phone kyon nahi utha rahe | kaha ho tum, phon kyo nahi utha rahe | 1 |
| 23 | खाना खाया की नही? | khana khaya ki nahi? | khana khaya ki nahi? | 0 |
| 24 | ठिक है, बाद मे बताता हु | theek hai, baad mein batata hoon | thik hai, baad me batata hu | 0 |
| 25 | बोहोत मजा आया यार | bahut maza aaya yaar | bohot maza aaya yaar | 0 |
| 26 | हाहाहा 😂 क्या बोल रहा है तू | hahaha 😂 kya bol raha hai tu | haahha 😂 kya bol raha hai tu | 1 |
| 27 | कल ५ बजे मिलते हैं | kal 5 baje milte hain | kal 5 baje milte hain | 0 |
| 28 | meeting 3 बजे है, late मत होना | meeting 3 baje hai, late mat hona | meeting 3 baje hai, late mat hona | 0 |
| 29 | हैप्पी बर्थडे भाई!!! 🎂 पार्टी कहाँ है? | happy birthday bhai!!! 🎂 party kahan hai? | happy birthday bhai!!! 🎂 party kaha hai? | 0 |
| 30 | ₹200 भेज दे, पेट्रोल भरवाना है | ₹200 bhej de, petrol bharwana hai | ₹200 bhej de, palan bahrvana hai | 2 |

jiwer counted errors 31,638 times. Our own code gave a different count 0 times.
