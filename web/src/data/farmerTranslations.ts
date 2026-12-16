export type FarmerLangCode = 'te' | 'kn' | 'ta' | 'en';

export interface FarmerLocaleCopy {
  code: FarmerLangCode;
  radioLabel: string;
  nativeName: string;
  statesServed: string;
  badge: string;
  sectionTitle: string;
  sectionSubtitle: string;
  ctaButton: string;
  posterTitle: string;
  posterSubtitle: string;
  posterScanPrompt: string;
  posterBenefit1: string;
  posterBenefit2: string;
  posterBenefit3: string;
  posterPrintBtn: string;
  modalTitle: string;
  modalSubtitle: string;
  langLegend: string;
  fullNameLabel: string;
  fullNameHint: string;
  fullNamePlaceholder: string;
  fullNameError: string;
  phoneLabel: string;
  phoneHint: string;
  phoneError: string;
  stateLabel: string;
  districtLabel: string;
  districtHint: string;
  districtPlaceholder: string;
  districtError: string;
  villageLabel: string;
  villagePlaceholder: string;
  cropsLabel: string;
  cropsHint: string;
  cropsPlaceholder: string;
  cropsError: string;
  qtyLabel: string;
  qtyPlaceholder: string;
  qtyError: string;
  timeframeLabel: string;
  consentLabel: string;
  consentError: string;
  submitBtn: string;
  submittingBtn: string;
  successTitle: string;
  successBody: string;
  whatsappSendBtn: string;
  closeLabel: string;
  popularCropsByBelt: {
    region: string;
    crops: string;
  }[];
  timeframes: string[];
}

export const FARMER_LOCALES: Record<FarmerLangCode, FarmerLocaleCopy> = {
  te: {
    code: 'te',
    radioLabel: 'తెలుగు (AP / TS)',
    nativeName: 'తెలుగు',
    statesServed: 'ఆంధ్రప్రదేశ్ & తెలంగాణ',
    badge: 'రైతుల నేరుగా పంట అమ్మకం • మధ్యవర్తులు లేరు',
    sectionTitle: 'రైతులు & FPOలు నేరుగా ONSFCకి పంట అమ్ముకోండి',
    sectionSubtitle:
      'వేరుశనగ, సోనా మసూరి వడ్లు, శనగలు, కందులు, గుంటూరు మిర్చి, పసుపు & మొక్కజొన్నను డిజిటల్ వేయింగ్ స్లిప్‌తో అదే రోజు RTGS / UPI పేమెంట్‌కు విక్రయించండి.',
    ctaButton: 'నా పంట వివరాలు నమోదు చేయండి (Sell Harvest)',
    posterTitle: 'రైతు సోదరులకు శుభవార్త — పంటకు మంచి ధర!',
    posterSubtitle: 'వేరుశనగ • సోనా మసూరి వడ్లు • శనగలు • కందులు • మిర్చి • మొక్కజొన్న',
    posterScanPrompt: 'QR స్కాన్ చేసి 1 నిమిషంలో మీ పేరు & పంట నమోదు చేయండి — మా సిబ్బంది మీకు కాల్ చేస్తారు:',
    posterBenefit1: 'పొలం / మండి వద్దే డిజిటల్ ధర్మకాంటా తూకం',
    posterBenefit2: 'అదే రోజు మీ బ్యాంక్ ఖాతాకు Instant RTGS / UPI',
    posterBenefit3: '5 నుండి 25 టన్నుల లోడ్లకు లారీ పికప్ సదుపాయం',
    posterPrintBtn: 'షాప్ / మండి కోసం తెలుగు QR పోస్టర్ ప్రింట్ చేయండి',
    modalTitle: 'రైతు / FPO పంట విక్రయ నమోదు (తెలుగు)',
    modalSubtitle: 'మీ మొబైల్ నంబర్ & పంట వివరాలు నమోదు చేయండి — ONSFC కొనుగోలు బృందం 24 గంటల్లో కాల్ చేస్తుంది.',
    langLegend: 'భాషను ఎంచుకోండి (Choose Language)',
    fullNameLabel: 'రైతు / FPO పేరు',
    fullNameHint: 'ఉదా: శ్రీనివాస రెడ్డి లేదా FPO పేరు',
    fullNamePlaceholder: 'మీ పూర్తి పేరు వ్రాయండి',
    fullNameError: 'దయచేసి కనీసం 2 అక్షరాల పేరు నమోదు చేయండి.',
    phoneLabel: '10 అంకెల మొబైల్ / వాట్సాప్ నంబర్',
    phoneHint: '6, 7, 8 లేదా 9తో మొదలయ్యే 10 అంకెలు (ఉదా: 9848012345)',
    phoneError: 'సరైన 10 అంకెల భారతీయ మొబైల్ నంబర్ నమోదు చేయండి.',
    stateLabel: 'రాష్ట్రం',
    districtLabel: 'జిల్లా & మండలం',
    districtHint: 'ఉదా: అనంతపురం - గుత్తి / కర్నూలు - డోన్ / గుంటూరు',
    districtPlaceholder: 'జిల్లా మరియు మండలం',
    districtError: 'దయచేసి మీ జిల్లా మరియు మండలం నమోదు చేయండి.',
    villageLabel: 'గ్రామం / మండి (ఐచ్ఛికం)',
    villagePlaceholder: 'గ్రామం పేరు',
    cropsLabel: 'అమ్మకానికి ఉన్న పంటలు',
    cropsHint: 'ఉదా: వేరుశనగ, సోనా మసూరి వడ్లు, శనగలు, కందులు, మిర్చి, మొక్కజొన్న',
    cropsPlaceholder: 'పంటల పేరు వ్రాయండి',
    cropsError: 'దయచేసి కనీసం ఒక పంట పేరు నమోదు చేయండి.',
    qtyLabel: 'అంచనా సరుకు (బస్తాలు లేదా టన్నులు)',
    qtyPlaceholder: 'ఉదా: 120 బస్తాలు / 6 టన్నులు',
    qtyError: 'దయచేసి అంచనా బస్తాలు లేదా టన్నులు వ్రాయండి.',
    timeframeLabel: 'ఎప్పుడు అమ్మడానికి సిద్ధంగా ఉంది?',
    consentLabel: 'రేట్లు మరియు పికప్ వివరాల కోసం ONSFC కొనుగోలు సిబ్బంది నాకు ఫోన్ / వాట్సాప్ చేయడానికి నా అంగీకారం ఉంది.',
    consentError: 'ముందుకు వెళ్లడానికి మీ కాల్ / వాట్సాప్ అంగీకారం టిక్ చేయండి.',
    submitBtn: 'వివరాలు పంపండి & కాల్ అభ్యర్థించండి',
    submittingBtn: 'నమోదు అవుతోంది...',
    successTitle: 'మీ పంట వివరాలు విజయవంతంగా నమోదయ్యాయి!',
    successBody: 'ధన్యవాదాలు. మా ప్రాంతీయ కొనుగోలు అధికారి మీకు త్వరలో కాల్ చేస్తారు. వెంటనే వాట్సాప్ ద్వారా పంపడానికి క్రింది బటన్ నొక్కండి.',
    whatsappSendBtn: 'వెంటనే ONSFC వాట్సాప్‌కు పంపండి',
    closeLabel: 'మూసివేయండి',
    popularCropsByBelt: [
      { region: 'అనంతపురం / గుత్తి / కదిరి / కల్యాణదుర్గ్', crops: 'వేరుశనగ, శనగలు, ఆముదాలు, చింతపండు' },
      { region: 'కర్నూలు / శ్రీకాకుళం / అరకు', crops: 'సోనా మసూరి, నువ్వులు, జీడిపప్పు, అరకు కాఫీ, మిరియాలు' },
      { region: 'గుంటూరు / దుగ్గిరాల / నిజామాబాద్ / జగిత్యాల', crops: 'తేజ మిర్చి, పసుపు (Haldi), నాన్-GMO సోయా, తాండూరు కంది' },
    ],
    timeframes: ['వెంటనే రెడీ (Immediate Lot)', 'ఈ వారం లోపు (Within 7 Days)', 'ఈ నెల కోత (This Harvest Month)'],
  },
  kn: {
    code: 'kn',
    radioLabel: 'ಕನ್ನಡ (Karnataka)',
    nativeName: 'ಕನ್ನಡ',
    statesServed: 'ಕರ್ನಾಟಕ (ಗಡಿ ಹಬ್ ಬಾಗೇಪಲ್ಲಿ - ಗುತ್ತಿ)',
    badge: 'ರೈತರಿಂದ ನೇರ ಖರೀದಿ • ಮಧ್ಯವರ್ತಿಗಳಿಲ್ಲ',
    sectionTitle: 'ರೈತರು & FPOಗಳು ನಿಮ್ಮ ಬೆಳೆಯನ್ನು ನೇರವಾಗಿ ONSFC ಗೆ ಮಾರಾಟ ಮಾಡಿ',
    sectionSubtitle:
      'ಶೇಂಗಾ, ರಾಗಿ, ಸೋನಾ ಮಸೂರಿ ಭತ್ತ, ತೊಗರಿ, ಕಡಲೆ, ಮೆಕ್ಕೆಜೋಳ ಮತ್ತು ಬ್ಯಾಡಗಿ ಮೆಣಸಿನಕಾಯಿಯನ್ನು ಡಿಜಿಟಲ್ ತೂಕದ ಚೀಟಿಯೊಂದಿಗೆ ಅದೇ ದಿನದ RTGS / UPI ಪಾವತಿಗೆ ಮಾರಾಟ ಮಾಡಿ.',
    ctaButton: 'ನನ್ನ ಬೆಳೆ ವಿವರ ನೋಂದಾಯಿಸಿ (Sell Harvest)',
    posterTitle: 'ರೈತ ಬಾಂಧವರಿಗೆ ಶುಭ ಸುದ್ದಿ — ನೇರ ಬೆಳೆ ಖರೀದಿ!',
    posterSubtitle: 'ಶೇಂಗಾ • ರಾಗಿ • ಸೋನಾ ಮಸೂರಿ • ತೊಗರಿ • ಕಡಲೆ • ಮೆಕ್ಕೆಜೋಳ • ಬ್ಯಾಡಗಿ ಮೆಣಸು',
    posterScanPrompt: 'QR ಸ್ಕ್ಯಾನ್ ಮಾಡಿ 1 ನಿಮಿಷದಲ್ಲಿ ನಿಮ್ಮ ಹೆಸರು ಮತ್ತು ಬೆಳೆ ದಾಖಲಿಸಿ — ನಮ್ಮ ಸಿಬ್ಬಂದಿ ನಿಮಗೆ ಕರೆ ಮಾಡುತ್ತಾರೆ:',
    posterBenefit1: 'ಜಮೀನು ಅಥವಾ APMC ಯಾರ್ಡ್‌ನಲ್ಲೇ ಡಿಜಿಟಲ್ ಧರ್ಮಕಾಂತ ತೂಕ',
    posterBenefit2: 'ಅದೇ ದಿನ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ Instant RTGS / UPI ಹಣ',
    posterBenefit3: '5 ರಿಂದ 25 ಟನ್ ಲೋಡ್‌ಗಳಿಗೆ ನೇರ ಲಾರಿ ಪಿಕಪ್ ವ್ಯವಸ್ಥೆ',
    posterPrintBtn: 'ಅಂಗಡಿ / APMC ಗಾಗಿ ಕನ್ನಡ QR ಪೋಸ್ಟರ್ ಪ್ರಿಂಟ್ ಮಾಡಿ',
    modalTitle: 'ರೈತ / FPO ಬೆಳೆ ಮಾರಾಟ ನೋಂದಣಿ (ಕನ್ನಡ)',
    modalSubtitle: 'ನಿಮ್ಮ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಮತ್ತು ಬೆಳೆ ವಿವರ ನೀಡಿ — ONSFC ಖರೀದಿ ತಂಡ 24 ಗಂಟೆಗಳಲ್ಲಿ ಕರೆ ಮಾಡುತ್ತದೆ.',
    langLegend: 'ಭಾಷೆ ಆಯ್ಕೆಮಾಡಿ (Choose Language)',
    fullNameLabel: 'ರೈತ / FPO ಹೆಸರು',
    fullNameHint: 'ಉದಾ: ಬಸವರಾಜ್ ಗೌಡ ಅಥವಾ FPO ಹೆಸರು',
    fullNamePlaceholder: 'ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರು ಬರೆಯಿರಿ',
    fullNameError: 'ದಯವಿಟ್ಟು ಕನಿಷ್ಠ 2 ಅಕ್ಷರಗಳ ಹೆಸರು ನಮೂದಿಸಿ.',
    phoneLabel: '10 ಅಂಕಿಯ ಮೊಬೈಲ್ / ವಾಟ್ಸಾಪ್ ಸಂಖ್ಯೆ',
    phoneHint: '6, 7, 8 ಅಥವಾ 9 ರಿಂದ ಪ್ರಾರಂಭವಾಗುವ 10 ಅಂಕಿ (ಉದಾ: 9845012345)',
    phoneError: 'ಸರಿಯಾದ 10 ಅಂಕಿಯ ಭಾರತೀಯ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ನಮೂದಿಸಿ.',
    stateLabel: 'ರಾಜ್ಯ',
    districtLabel: 'ಜಿಲ್ಲೆ ಮತ್ತು ತಾಲೂಕು',
    districtHint: 'ಉದಾ: ಚಿಕ್ಕಬಳ್ಳಾಪುರ - ಬಾಗೇಪಲ್ಲಿ / ಕಲಬುರಗಿ / ಗಂಗಾವತಿ',
    districtPlaceholder: 'ಜಿಲ್ಲೆ ಮತ್ತು ತಾಲೂಕು',
    districtError: 'ದಯವಿಟ್ಟು ನಿಮ್ಮ ಜಿಲ್ಲೆ ಮತ್ತು ತಾಲೂಕು ನಮೂದಿಸಿ.',
    villageLabel: 'ಗ್ರಾಮ / APMC (ಐಚ್ಛಿಕ)',
    villagePlaceholder: 'ಗ್ರಾಮದ ಹೆಸರು',
    cropsLabel: 'ಮಾರಾಟಕ್ಕೆ ಲಭ್ಯವಿರುವ ಬೆಳೆಗಳು',
    cropsHint: 'ಉದಾ: ಶೇಂಗಾ, ರಾಗಿ, ತೊಗರಿ, ಕಡಲೆ, ಸೋನಾ ಮಸೂರಿ, ಮೆಕ್ಕೆಜೋಳ',
    cropsPlaceholder: 'ಬೆಳೆಗಳ ಹೆಸರು ನಮೂದಿಸಿ',
    cropsError: 'ದಯವಿಟ್ಟು ಕನಿಷ್ಠ ಒಂದು ಬೆಳೆ ಹೆಸರನ್ನು ನಮೂದಿಸಿ.',
    qtyLabel: 'ಅಂದಾಜು ಪ್ರಮಾಣ (ಚೀಲ ಅಥವಾ ಟನ್)',
    qtyPlaceholder: 'ಉದಾ: 150 ಚೀಲ / 8 ಟನ್',
    qtyError: 'ದಯವಿಟ್ಟು ಅಂದಾಜು ಚೀಲ ಅಥವಾ ಟನ್ ಸಂಖ್ಯೆಯನ್ನು ನಮೂದಿಸಿ.',
    timeframeLabel: 'ಯಾವಾಗ ಲೋಡಿಂಗ್‌ಗೆ ಸಿದ್ಧವಿದೆ?',
    consentLabel: 'ಬೆಲೆ ಮತ್ತು ಪಿಕಪ್ ಮಾಹಿತಿಗಾಗಿ ONSFC ಖರೀದಿ ಸಿಬ್ಬಂದಿ ನನಗೆ ಕರೆ / ವಾಟ್ಸಾಪ್ ಮಾಡಲು ನನ್ನ ಒಪ್ಪಿಗೆ ಇದೆ.',
    consentError: 'ಮುಂದುವರೆಯಲು ದಯವಿಟ್ಟು ಕರೆ / ವಾಟ್ಸಾಪ್ ಒಪ್ಪಿಗೆಯನ್ನು ಟಿಕ್ ಮಾಡಿ.',
    submitBtn: 'ವಿವರ ಕಳುಹಿಸಿ & ಕರೆ ವಿನಂತಿಸಿ',
    submittingBtn: 'ನೋಂದಣಿಯಾಗುತ್ತಿದೆ...',
    successTitle: 'ನಿಮ್ಮ ಬೆಳೆ ವಿವರ ಯಶಸ್ವಿಯಾಗಿ ದಾಖಲಾಗಿದೆ!',
    successBody: 'ಧನ್ಯವಾದಗಳು. ನಮ್ಮ ಪ್ರಾದೇಶಿಕ ಖರೀದಿ ಅಧಿಕಾರಿ ಶೀಘ್ರದಲ್ಲೇ ನಿಮಗೆ ಕರೆ ಮಾಡುತ್ತಾರೆ. ತಕ್ಷಣ ವಾಟ್ಸಾಪ್‌ಗೆ ಕಳುಹಿಸಲು ಕೆಳಗಿನ ಬಟನ್ ಒತ್ತಿರಿ.',
    whatsappSendBtn: 'ತಕ್ಷಣ ONSFC ವಾಟ್ಸಾಪ್‌ಗೆ ಕಳುಹಿಸಿ',
    closeLabel: 'ಮುಚ್ಚಿ',
    popularCropsByBelt: [
      { region: 'ಬಾಗೇಪಲ್ಲಿ / ತಿಪಟೂರು / ತುಮಕೂರು / ಚಾಮರಾಜನಗರ', crops: 'ರಾಗಿ, ಕೊಬ್ಬರಿ (Copra), ಶೇಂಗಾ, ಅರಿಶಿನ (Turmeric), ಹುಣಸೆ' },
      { region: 'ಚಿಕ್ಕಮಗಳೂರು / ಕೊಡಗು / ಹಾಸನ / ಸಕಲೇಶಪುರ', crops: 'ಕಾಫಿ (Coffee), ಕರಿಮೆಣಸು (Pepper), ಏಲಕ್ಕಿ, ಒಣ ಶುಂಠಿ' },
      { region: 'ಕಲಬುರಗಿ / ಬ್ಯಾಡಗಿ / ಗಂಗಾವತಿ', crops: 'ತೊಗರಿ ಬೇಳೆ, ಬ್ಯಾಡಗಿ ಮೆಣಸು, ಕಡಲೆ, ಸೋನಾ ಮಸೂರಿ' },
    ],
    timeframes: ['ತಕ್ಷಣ ಸಿದ್ಧವಿದೆ (Immediate Lot)', 'ಈ ವಾರದಲ್ಲಿ (Within 7 Days)', 'ಈ ತಿಂಗಳ ಕಟಾವು (This Harvest Month)'],
  },
  ta: {
    code: 'ta',
    radioLabel: 'தமிழ் (TN / PY)',
    nativeName: 'தமிழ்',
    statesServed: 'தமிழ்நாடு & புதுச்சேரி',
    badge: 'விவசாயிகளிடமிருந்து நேரடி கொள்முதல்',
    sectionTitle: 'விவசாயிகள் & FPO-க்கள் உங்கள் விளைபொருளை நேரடியாக ONSFC-க்கு விற்கவும்',
    sectionSubtitle:
      'மக்காச்சோளம், நெல், நிலக்கடலை, ஈரோடு மஞ்சள், உளுந்து, பாசிப்பயறு & மிளகாயை டிஜிட்டல் எடை சீட்டுடன் அதே நாள் RTGS / UPI பணத்திற்கு விற்பனை செய்யுங்கள்.',
    ctaButton: 'என் விளைபொருள் விவரம் பதிவு செய்ய (Sell Harvest)',
    posterTitle: 'விவசாயிகளுக்கு நற்செய்தி — நேரடி பண்ணை கொள்முதல்!',
    posterSubtitle: 'மக்காச்சோளம் • நெல் • நிலக்கடலை • மஞ்சள் • உளுந்து • பருத்தி',
    posterScanPrompt: 'QR ஸ்கேன் செய்து 1 நிமிடத்தில் உங்கள் பெயர் & பயிர் விவரத்தை பதிவு செய்யுங்கள் — எங்கள் குழு உங்களை அழைக்கும்:',
    posterBenefit1: 'பண்ணை அல்லது மண்டியிலேயே டிஜிட்டல் தர்மகாண்டா எடை',
    posterBenefit2: 'அதே நாளில் உங்கள் வங்கிக் கணக்கிற்கு Instant RTGS / UPI',
    posterBenefit3: '5 முதல் 25 டன் லோடுக்கு நேரடி லாரி பிக்கப் வசதி',
    posterPrintBtn: 'கடை / மண்டிக்கான தமிழ் QR போஸ்டர் பிரிண்ட் செய்ய',
    modalTitle: 'விவசாயி / FPO விளைபொருள் விற்பனை பதிவு (தமிழ்)',
    modalSubtitle: 'உங்கள் மொபைல் எண் & பயிர் விவரத்தை பதிவு செய்யவும் — ONSFC கொள்முதல் குழு 24 மணி நேரத்தில் அழைக்கும்.',
    langLegend: 'மொழியைத் தேர்ந்தெடுக்கவும் (Choose Language)',
    fullNameLabel: 'விவசாயி / FPO பெயர்',
    fullNameHint: 'எ.கா: முருகேசன் அல்லது FPO பெயர்',
    fullNamePlaceholder: 'உங்கள் முழுப் பெயரை எழுதவும்',
    fullNameError: 'குறைந்தது 2 எழுத்துகள் கொண்ட பெயரை உள்ளிடவும்.',
    phoneLabel: '10 இலக்க மொபைல் / வாட்ஸ்அப் எண்',
    phoneHint: '6, 7, 8 அல்லது 9-ல் தொடங்கும் 10 இலக்க எண் (எ.கா: 9840012345)',
    phoneError: 'சரியான 10 இலக்க இந்திய மொபைல் எண்ணை உள்ளிடவும்.',
    stateLabel: 'மாநிலம்',
    districtLabel: 'மாவட்டம் & தாலுகா',
    districtHint: 'எ.கா: ஈரோடு / பெரம்பலூர் / தஞ்சாவூர் / சேலம்',
    districtPlaceholder: 'மாவட்டம் மற்றும் தாலுகா',
    districtError: 'தயவுசெய்து உங்கள் மாவட்டம் மற்றும் தாலுகாவை உள்ளிடவும்.',
    villageLabel: 'கிராமம் / மண்டி (விருப்பம்)',
    villagePlaceholder: 'கிராமத்தின் பெயர்',
    cropsLabel: 'விற்பனைக்கு தயாராக உள்ள பயிர்கள்',
    cropsHint: 'எ.கா: மக்காச்சோளம், நிலக்கடலை, நெல், மஞ்சள், உளுந்து',
    cropsPlaceholder: 'பயிரின் பெயரை உள்ளிடவும்',
    cropsError: 'குறைந்தது ஒரு பயிரின் பெயரை உள்ளிடவும்.',
    qtyLabel: 'மதிப்பிடப்பட்ட அளவு (மூட்டை அல்லது டன்)',
    qtyPlaceholder: 'எ.கா: 100 மூட்டை / 7 டன்',
    qtyError: 'தயவுசெய்து மூட்டை அல்லது டன் அளவை உள்ளிடவும்.',
    timeframeLabel: 'எப்போது விற்கத் தயாராக உள்ளது?',
    consentLabel: 'விலை மற்றும் லாரி பிக்கப் விவரங்களுக்கு ONSFC கொள்முதல் குழு என்னை தொலைபேசி / வாட்ஸ்அப்பில் தொடர்பு கொள்ள சம்மதிக்கிறேன்.',
    consentError: 'தொடர அழைப்பு / வாட்ஸ்அப் சம்மதத்தை டிக் செய்யவும்.',
    submitBtn: 'விவரம் அனுப்பு & அழைப்பு கோரு',
    submittingBtn: 'பதிவு செய்யப்படுகிறது...',
    successTitle: 'உங்கள் விளைபொருள் விவரம் வெற்றிகரமாக பதிவு செய்யப்பட்டது!',
    successBody: 'நன்றி. எங்கள் பிராந்திய கொள்முதல் அதிகாரி விரைவில் உங்களை அழைப்பார். உடனடியாக வாட்ஸ்அப்பில் அனுப்ப கீழே உள்ள பட்டனை அழுத்தவும்.',
    whatsappSendBtn: 'உடனே ONSFC வாட்ஸ்அப்பிற்கு அனுப்பவும்',
    closeLabel: 'மூடு',
    popularCropsByBelt: [
      { region: 'ஈரோடு / காங்கேயம் / பொள்ளாச்சி', crops: 'ஈரோடு மஞ்சள், எள் (Sesame), கொப்பரை (Copra), நிலக்கடலை' },
      { region: 'பண்ருட்டி / கரூர் / நீலகிரி / தேனி', crops: 'முந்திரி (Cashew), உலர் முருங்கை (Moringa), நீலகிரி தேயிலை & மிளகு' },
      { region: 'தஞ்சாவூர் / விருதுநகர் / பெரம்பலூர்', crops: 'நெல், உளுந்து, கொத்தமல்லி (Coriander), மக்காச்சோளம், மிளகாய்' },
    ],
    timeframes: ['உடனே தயார் (Immediate Lot)', 'இந்த வாரம் (Within 7 Days)', 'இந்த மாத அறுவடை (This Harvest Month)'],
  },
  en: {
    code: 'en',
    radioLabel: 'English (All 4 States)',
    nativeName: 'English',
    statesServed: 'AP, Telangana, Karnataka, Tamil Nadu & Puducherry',
    badge: '100% Consent-Based Direct Grower & FPO Intake',
    sectionTitle: 'Farmers, Commercial Farms & FPOs: Sell Harvest Direct to ONSFC',
    sectionSubtitle:
      'Skip layered mandi deductions. Register Groundnut, Sona Masoori Paddy, Bengal Gram, Toor Dal, Chillies, Turmeric, Maize & Ragi lots for digital weighbridge slip & same-day RTGS/UPI payout.',
    ctaButton: 'Register Your Harvest for Direct Pickup',
    posterTitle: 'Direct Farm-Gate Procurement — Higher Net Realization',
    posterSubtitle: 'Groundnut • Sona Masoori • Bengal Gram • Toor Dal • Chillies • Maize • Turmeric',
    posterScanPrompt: 'Scan QR to submit your mobile & crop availability in 60 seconds — our state officer calls you directly:',
    posterBenefit1: 'Transparent electronic weighbridge slip at village or APMC yard',
    posterBenefit2: 'Same-day instant RTGS / IMPS / UPI payment before dispatch',
    posterBenefit3: 'Direct 5 MT to 25 MT truck lifting across 151 crop belts',
    posterPrintBtn: 'Print Shop / Mandi Counter QR Flyer',
    modalTitle: 'Direct Farmer & FPO Harvest Intake (English)',
    modalSubtitle: 'Voluntary farmer/FPO registration. Our local regional team calls back within 24 hours in your local language.',
    langLegend: 'Preferred Language',
    fullNameLabel: 'Farmer / Commercial Farm / FPO Name',
    fullNameHint: 'Full name or registered Producer Company / Farm name',
    fullNamePlaceholder: 'Enter full name or FPO title',
    fullNameError: 'Please enter a valid name (at least 2 characters).',
    phoneLabel: '10-Digit Mobile / WhatsApp Number',
    phoneHint: 'Valid 10-digit Indian mobile starting with 6, 7, 8 or 9',
    phoneError: 'Enter a valid 10-digit Indian mobile number starting with 6-9.',
    stateLabel: 'State',
    districtLabel: 'District & Mandal / Taluk',
    districtHint: 'e.g. Anantapur - Gooty / Kalaburagi / Erode / Miryalaguda',
    districtPlaceholder: 'District and Mandal / Taluk',
    districtError: 'Please enter your District and Mandal / Taluk.',
    villageLabel: 'Village / Mandi Yard (Optional)',
    villagePlaceholder: 'Village or yard name',
    cropsLabel: 'Harvested Crops Ready to Sell',
    cropsHint: 'e.g. Groundnut Pods/Kernels, Sona Masoori Paddy, Bengal Gram, Toor, Chillies, Maize',
    cropsPlaceholder: 'List your crops ready to sell',
    cropsError: 'Please enter at least one agricultural commodity.',
    qtyLabel: 'Estimated Stock Quantity (Bags or MT)',
    qtyPlaceholder: 'e.g. 150 Bags / 8 Tons',
    qtyError: 'Please indicate approximate bags or metric tons available.',
    timeframeLabel: 'Expected Loading Timeframe',
    consentLabel: 'I consent to ONSFC Agri Solutions contacting me via phone or WhatsApp with harvest pricing and truck pickup schedules.',
    consentError: 'Please check consent so our staff can call or message you.',
    submitBtn: 'Submit Harvest Lot & Request Callback',
    submittingBtn: 'Submitting Registration...',
    successTitle: 'Harvest Lot Registered Successfully!',
    successBody: 'Thank you. Our regional procurement team has queued your harvest lead and will reach out shortly. You can also send this slip directly on WhatsApp below.',
    whatsappSendBtn: 'Send Slip Directly via WhatsApp',
    closeLabel: 'Close',
    popularCropsByBelt: [
      { region: 'AP & Telangana Export Belts', crops: 'Nizamabad/Duggirala Turmeric, Sesame, Guntur Chillies, Araku Coffee, Palasa Cashew, Castor' },
      { region: 'Karnataka Export Belts', crops: 'Chikmagalur/Coorg Coffee & Black Pepper, Tiptur Copra, Byadgi Chilli, Kalaburagi Toor, Ragi' },
      { region: 'Tamil Nadu Export Belts', crops: 'Erode Turmeric, Kangeyam Sesame, Panruti Cashew, Pollachi Copra, Nilgiris Tea, Karur Moringa' },
    ],
    timeframes: ['Immediate Lot Ready', 'Within Next 7 Days', 'Upcoming Harvest (This Month)'],
  },
};
