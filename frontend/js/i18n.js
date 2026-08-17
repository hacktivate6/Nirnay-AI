/**
 * Nirnay AI — Multilingual & i18n Translation Engine
 * Global Header Language Selector & Centralized Translation Framework.
 */

const NIRNAY_SUPPORTED_LANGUAGES = [
    { code: "en", name: "English", label: "English", symbol: "🇬🇧", script: "EN" },
    { code: "hi", name: "Hindi", label: "हिन्दी", symbol: "🇮🇳", script: "अ" },
    { code: "or", name: "Odia", label: "ଓଡ଼ିଆ", symbol: "🇮🇳", script: "ଅ" },
    { code: "bn", name: "Bengali", label: "বাংলা", symbol: "🇮🇳", script: "অ" },
    { code: "mr", name: "Marathi", label: "मराठी", symbol: "🇮🇳", script: "म" },
    { code: "ta", name: "Tamil", label: "தமிழ்", symbol: "🇮🇳", script: "அ" },
    { code: "te", name: "Telugu", label: "తెలుగు", symbol: "🇮🇳", script: "అ" },
    { code: "kn", name: "Kannada", label: "ಕನ್ನಡ", symbol: "🇮🇳", script: "ಅ" },
    { code: "ml", name: "Malayalam", label: "മലയാളം", symbol: "🇮🇳", script: "അ" },
    { code: "gu", name: "Gujarati", label: "ગુજરાતી", symbol: "🇮🇳", script: "અ" },
    { code: "pa", name: "Punjabi", label: "ਪੰਜਾਬੀ", symbol: "🇮🇳", script: "ਅ" }
];

const I18N_DICTIONARY = {
    en: {
        brandName: "Nirnay AI",
        brandSubtitle: "Civic Intelligence Platform",
        navHome: "Home",
        navSubmit: "Submit Grievance",
        navMyGrievances: "My Grievances",
        navTrack: "Track",
        navPublicWorks: "Public Works",
        navAnalytics: "Analytics",
        navDashboard: "Dashboard",
        navLogin: "Login",
        navRegister: "Register",
        navLogout: "Logout",
        navOfficerPortal: "Officer Portal",
        
        // Forms & Buttons
        useCurrentLocationBtn: "📍 Use My Current Location",
        selectLocationMapBtn: "🗺️ Select Location on Map",
        describeVoiceTitle: "Describe by Voice",
        startRecordingBtn: "🎙️ Start Recording",
        stopRecordingBtn: "⏹️ Stop Recording",
        uploadAudioBtn: "📁 Upload Audio",
        detailedDescriptionTitle: "Detailed Description",
        descriptionPlaceholder: "Describe your problem in your own words (what happened, how long it has been present, severity)...",
        submitGrievanceBtn: "Submit Grievance →",
        locationCapturedLabel: "Location Captured:",
        addressPlaceholder: "Street address, landmark, locality name",

        // Verification & Feedback
        verificationPrompt: "Was this issue actually resolved?",
        verificationYes: "✓ YES — Issue Resolved",
        verificationNo: "✕ NO — Reopen Issue",
        reopenReasonPlaceholder: "Please describe why the issue is not resolved...",
        reopenSubmitBtn: "Submit Reopen Request",
        reopenCancelBtn: "Cancel",

        // Public Works
        proposeWorkTitle: "Propose a New Small Public Work",
        projectTitleLabel: "Project Title",
        projectDescLabel: "Project Description & Civic Need",
        locationAreaLabel: "Location / Area",
        estimatedCostLabel: "Estimated Cost",
        allocatedBudgetLabel: "Allocated Budget",
        submitProposalBtn: "Submit Project Proposal",
        viewProjectDetailsBtn: "View Project Details →",
        communityAdvisoryNote: "ℹ️ Community prioritization is advisory and informs government budget allocation decisions.",
        
        // Auth & Portal
        signInTitle: "Citizen Sign In",
        signUpTitle: "Create Account",
        officerPortalTitle: "Officer & Staff Portal",
        usernameLabel: "Username or Email",
        passwordLabel: "Password",
        nameLabel: "Full Name / Username",

        // Notifications
        notificationsTitle: "Notifications",
        markAllRead: "Mark all read",
        noNotifications: "No new notifications",

        // Officer Translation Controls
        officerComplaintTitle: "Citizen Grievance Submission",
        originalLanguageLabel: "Original Language:",
        translateToBtn: "Translate to Preferred Language",
        showOriginalBtn: "Show Original Text",
        officerPreferredLangLabel: "Officer Preferred Language:",
        translatedBadge: "Translated Version",

        // Status Labels
        statusSubmitted: "Submitted",
        statusUnderReview: "Under Review",
        statusAssigned: "Assigned",
        statusInProgress: "In Progress",
        statusResolved: "Resolved",
        statusVerification: "Citizen Verification",
        statusReopened: "Reopened",
        statusClosed: "Closed",

        // Error Messages
        errVoiceFailed: "Voice recording or transcription failed. Please try again or type description.",
        errLocationUnavailable: "Location service unavailable. Please click on map to select location.",
        errImageUnclear: "Image evidence unclear. Please upload a clear photo or document.",
        errAiLowConfidence: "AI confidence low. Complaint queued for human officer triage.",
        errUploadFailed: "Evidence file upload failed. Please try again."
    },
    hi: {
        brandName: "निर्णय AI",
        brandSubtitle: "नागरिक आसूचना मंच",
        navHome: "मुख्य पृष्ठ",
        navSubmit: "शिकायत दर्ज करें",
        navMyGrievances: "मेरी शिकायतें",
        navTrack: "ट्रैक करें",
        navPublicWorks: "सार्वजनिक कार्य",
        navAnalytics: "विश्लेषण",
        navDashboard: "डैशबोर्ड",
        navLogin: "लॉगिन",
        navRegister: "पंजीकरण",
        navLogout: "लॉगआउट",
        navOfficerPortal: "अधिकारी पोर्टल",

        useCurrentLocationBtn: "📍 मेरे वर्तमान स्थान का उपयोग करें",
        selectLocationMapBtn: "🗺️ मानचित्र पर स्थान चुनें",
        describeVoiceTitle: "आवाज द्वारा विवरण दें",
        startRecordingBtn: "🎙️ रिकॉर्डिंग शुरू करें",
        stopRecordingBtn: "⏹️ रिकॉर्डिंग रोकें",
        uploadAudioBtn: "📁 ऑडियो अपलोड करें",
        detailedDescriptionTitle: "विस्तृत विवरण",
        descriptionPlaceholder: "अपनी समस्या का अपनी भाषा में वर्णन करें (क्या हुआ, कब से है, गंभीरता)...",
        submitGrievanceBtn: "शिकायत दर्ज करें →",
        locationCapturedLabel: "स्थान दर्ज हुआ:",
        addressPlaceholder: "सड़क का पता, लैंडमार्क, क्षेत्र का नाम",

        verificationPrompt: "क्या इस समस्या का वास्तव में समाधान हो गया था?",
        verificationYes: "✓ हाँ — समस्या हल हो गई",
        verificationNo: "✕ नहीं — शिकायत पुनः खोलें",
        reopenReasonPlaceholder: "कृपया बताएं कि समस्या का समाधान क्यों नहीं हुआ...",
        reopenSubmitBtn: "पुनः खोलने का अनुरोध भेजें",
        reopenCancelBtn: "रद्द करें",

        proposeWorkTitle: "नए छोटे सार्वजनिक कार्य का प्रस्ताव दें",
        projectTitleLabel: "परियोजना का शीर्षक",
        projectDescLabel: "परियोजना विवरण और नागरिक आवश्यकता",
        locationAreaLabel: "स्थान / क्षेत्र",
        estimatedCostLabel: "अनुमानित लागत",
        allocatedBudgetLabel: "आवंटित बजट",
        submitProposalBtn: "प्रस्ताव सबमिट करें",
        viewProjectDetailsBtn: "परियोजना विवरण देखें →",
        communityAdvisoryNote: "ℹ️ सामुदायिक प्राथमिकता सलाहकार है और सरकारी बजट निर्णय में सहायता करती है।",

        signInTitle: "नागरिक साइन इन",
        signUpTitle: "खाता बनाएं",
        officerPortalTitle: "अधिकारी और कर्मचारी पोर्टल",
        usernameLabel: "उपयोगकर्ता नाम या ईमेल",
        passwordLabel: "पासवर्ड",
        nameLabel: "पूरा नाम / उपयोगकर्ता नाम",

        notificationsTitle: "सूचनाएं",
        markAllRead: "सभी को पढ़ा हुआ मानें",
        noNotifications: "कोई नई सूचना नहीं",

        officerComplaintTitle: "नागरिक शिकायत प्रविष्टि",
        originalLanguageLabel: "मूल भाषा:",
        translateToBtn: "पसंदीदा भाषा में अनुवाद करें",
        showOriginalBtn: "मूल पाठ देखें",
        officerPreferredLangLabel: "अधिकारी की पसंदीदा भाषा:",
        translatedBadge: "अनूदित संस्करण",

        statusSubmitted: "प्रस्तुत",
        statusUnderReview: "समीक्षा में",
        statusAssigned: "सौंपा गया",
        statusInProgress: "कार्य प्रगति पर",
        statusResolved: "समाधान किया गया",
        statusVerification: "नागरिक सत्यापन",
        statusReopened: "पुनः खोला गया",
        statusClosed: "बंद किया गया",

        errVoiceFailed: "वॉयस रिकॉर्डिंग विफल रही। कृपया पुनः प्रयास करें या विवरण टाइप करें।",
        errLocationUnavailable: "स्थान सेवा उपलब्ध नहीं है। कृपया स्थान चुनने के लिए मानचित्र पर क्लिक करें।",
        errImageUnclear: "चित्र स्पष्ट नहीं है। कृपया एक स्पष्ट फोटो अपलोड करें।",
        errAiLowConfidence: "AI आत्मविश्वास कम है। शिकायत अधिकारी समीक्षा हेतु कतारबद्ध है।",
        errUploadFailed: "फाइल अपलोड विफल रहा। कृपया पुनः प्रयास करें।"
    },
    or: {
        brandName: "ନିର୍ଣ୍ଣୟ AI",
        brandSubtitle: "ନାଗରିକ ଗୁପ୍ତଚର ମଞ୍ଚ",
        navHome: "ମୁଖ୍ୟ ପୃଷ୍ଠା",
        navSubmit: "ଅଭିଯୋଗ ଦାଖଲ",
        navMyGrievances: "ମୋର ଅଭିଯୋଗ",
        navTrack: "ଟ୍ରାକ୍",
        navPublicWorks: "ସାର୍ବଜନୀନ କାର୍ଯ୍ୟ",
        navAnalytics: "ବିଶ୍ଳେଷଣ",
        navDashboard: "ଡ୍ୟାସବୋର୍ଡ",
        navLogin: "ଲଗଇନ୍",
        navRegister: "ପଞ୍ଜୀକରଣ",
        navLogout: "ଲଗଆଉଟ୍",
        navOfficerPortal: "ଅଧିକାରୀ ପୋର୍ଟାଲ",

        useCurrentLocationBtn: "📍 ମୋର ବର୍ତ୍ତମାନର ସ୍ଥାନ ବ୍ୟବହାର କରନ୍ତୁ",
        selectLocationMapBtn: "🗺️ ମାନଚିତ୍ରରେ ସ୍ଥାନ ବାଛନ୍ତୁ",
        describeVoiceTitle: "ସ୍ୱର ମାଧ୍ୟମରେ ବର୍ଣ୍ଣନା କରନ୍ତୁ",
        startRecordingBtn: "🎙️ ରେକର୍ଡିଂ ଆରମ୍ଭ କରନ୍ତୁ",
        stopRecordingBtn: "⏹️ ରେକର୍ଡିଂ ବନ୍ଦ କରନ୍ତୁ",
        uploadAudioBtn: "📁 ଅଡିଓ ଅପଲୋଡ୍ କରନ୍ତୁ",
        detailedDescriptionTitle: "ବିସ୍ତୃତ ବିବରଣୀ",
        descriptionPlaceholder: "ଆପଣଙ୍କର ସମସ୍ୟା ନିଜ ଭାଷାରେ ବର୍ଣ୍ଣନା କରନ୍ତୁ...",
        submitGrievanceBtn: "ଅଭିଯୋଗ ଦାଖଲ କରନ୍ତୁ →",
        locationCapturedLabel: "ସ୍ଥାନ ଚିହ୍ନଟ:",
        addressPlaceholder: "ରାସ୍ତା ଠିକଣା, ସ୍ଥାନୀୟ ନାମ",

        verificationPrompt: "ଏହି ସମସ୍ୟା ପ୍ରକୃତରେ ସମାଧାନ ହୋଇଛି କି?",
        verificationYes: "✓ ହଁ — ସମସ୍ୟା ସମାଧାନ ହୋଇଛି",
        verificationNo: "✕ ନା — ପୁନର୍ବାର ଖୋଲନ୍ତୁ",
        reopenReasonPlaceholder: "ସମସ୍ୟା ସମାଧାନ ନହେବାର କାରଣ ଲେଖନ୍ତୁ...",
        reopenSubmitBtn: "ପୁନର୍ବାର ଖୋଲିବା ଅନୁରୋଧ",
        reopenCancelBtn: "ବାତିଲ୍",

        proposeWorkTitle: "ନୂତନ କ୍ଷୁଦ୍ର ସାର୍ବଜନୀନ କାର୍ଯ୍ୟର ପ୍ରସ୍ତାବ ଦିଅନ୍ତୁ",
        projectTitleLabel: "ପ୍ରକଳ୍ପର ଶୀର୍ଷକ",
        projectDescLabel: "ପ୍ରକଳ୍ପ ବିବରଣୀ",
        locationAreaLabel: "ସ୍ଥାନ / ଅଞ୍ଚଳ",
        estimatedCostLabel: "ଆକଳନ ଖର୍ଚ୍ଚ",
        allocatedBudgetLabel: "ଆବଣ୍ଟିତ ବଜେଟ୍",
        submitProposalBtn: "ପ୍ରସ୍ତାବ ଦାଖଲ",
        viewProjectDetailsBtn: "ପ୍ରକଳ୍ପ ବିବରଣୀ ଦେଖନ୍ତୁ →",
        communityAdvisoryNote: "ℹ️ ସମ୍ପ୍ରଦାୟ ପ୍ରାଥମିକତା ପରାମର୍ଶଦାତା।",

        signInTitle: "ନାଗରିକ ଲଗଇନ୍",
        signUpTitle: "ଖାତା ଖୋଲନ୍ତୁ",
        officerPortalTitle: "ଅଧିକାରୀ ଓ କର୍ମଚାରୀ ପୋର୍ଟାଲ",
        usernameLabel: "ବ୍ୟବହାରକାରୀ ନାମ କିମ୍ବା ଇମେଲ୍",
        passwordLabel: "ପାସୱାର୍ଡ",
        nameLabel: "ପୂରା ନାମ",

        notificationsTitle: "ବିଜ୍ଞପ୍ତି",
        markAllRead: "ସମସ୍ତ ପଢାଯାଇଛି ଚିହ୍ନଟ କରନ୍ତୁ",
        noNotifications: "କୌଣସି ନୂତନ ବିଜ୍ଞପ୍ତି ନାହିଁ",

        officerComplaintTitle: "ନାଗରିକ ଅଭିଯୋଗ",
        originalLanguageLabel: "ମୂଳ ଭାଷା:",
        translateToBtn: "ଅନୁବାଦ କରନ୍ତୁ",
        showOriginalBtn: "ମୂଳ ଲେଖା ଦେଖନ୍ତୁ",
        officerPreferredLangLabel: "ଅଧିକାରୀଙ୍କ ପସନ୍ଦର ଭାଷା:",
        translatedBadge: "ଅନୁବାଦିତ ସଂସ୍କରଣ",

        statusSubmitted: "ସମର୍ପିତ",
        statusUnderReview: "ସମୀକ୍ଷାରେ",
        statusAssigned: "ନ୍ୟସ୍ତ",
        statusInProgress: "କାର୍ଯ୍ୟ ଚାଲିଛି",
        statusResolved: "ସମାଧାନ ହୋଇଛି",
        statusVerification: "ନାଗରିକ ଯାଞ୍ଚ",
        statusReopened: "ପୁନର୍ବାର ଖୋଲାଯାଇଛି",
        statusClosed: "ବନ୍ଦ ହୋଇଛି",

        errVoiceFailed: "ସ୍ୱର ରେକର୍ଡିଂ ବିଫଳ ହୋଇଛି। ପୁନର୍ବାର ଚେଷ୍ଟା କରନ୍ତୁ।",
        errLocationUnavailable: "ସ୍ଥାନ ସେବା ଉପଲବ୍ଧ ନାହିଁ।",
        errImageUnclear: "ଫଟୋ ସ୍ପଷ୍ଟ ନୁହେଁ।",
        errAiLowConfidence: "AI ନିଶ୍ଚିତତା କମ୍।",
        errUploadFailed: "ଅପଲୋଡ୍ ବିଫଳ ହୋଇଛି।"
    },
    bn: {
        brandName: "নির্ণয় AI",
        brandSubtitle: "নাগরিক গোয়েন্দা প্ল্যাটফর্ম",
        navHome: "হোম",
        navSubmit: "অভিযোগ জমা দিন",
        navMyGrievances: "আমার অভিযোগ",
        navTrack: "ট্র্যাক",
        navPublicWorks: "জনকল্যাণমূলক কাজ",
        navAnalytics: "বিশ্লেষণ",
        navDashboard: "ড্যাশবোর্ড",
        navLogin: "লগইন",
        navRegister: "নিবন্ধন",
        navLogout: "লগআউট",
        navOfficerPortal: "অফিসার পোর্টাল",

        useCurrentLocationBtn: "📍 আমার বর্তমান অবস্থান ব্যবহার করুন",
        selectLocationMapBtn: "🗺️ মানচিত্রে অবস্থান নির্বাচন করুন",
        describeVoiceTitle: "কণ্ঠস্বরের মাধ্যমে বর্ণনা করুন",
        startRecordingBtn: "🎙️ রেকর্ডিং শুরু করুন",
        stopRecordingBtn: "⏹️ রেকর্ডিং বন্ধ করুন",
        uploadAudioBtn: "📁 অডিও আপলোড করুন",
        detailedDescriptionTitle: "বিস্তারিত বিবরণ",
        descriptionPlaceholder: "আপনার নিজের ভাষায় সমস্যাটি বর্ণনা করুন...",
        submitGrievanceBtn: "অভিযোগ জমা দিন →",
        locationCapturedLabel: "অবস্থান ক্যাপচার করা হয়েছে:",
        addressPlaceholder: "রাস্তার ঠিকানা, ল্যান্ডমার্ক",

        verificationPrompt: "সমস্যাটি কি সত্যিই সমাধান করা হয়েছে?",
        verificationYes: "✓ হ্যাঁ — সমাধান হয়েছে",
        verificationNo: "✕ না — পুনরায় খুলুন",
        reopenReasonPlaceholder: "সমাধান না হওয়ার কারণ লিখুন...",
        reopenSubmitBtn: "পুনরায় খোলার অনুরোধ",
        reopenCancelBtn: "বাতিল",

        proposeWorkTitle: "নতুন ক্ষুদ্র জনকল্যাণমূলক কাজের প্রস্তাব দিন",
        projectTitleLabel: "প্রকল্পের শিরোনাম",
        projectDescLabel: "প্রকল্পের বিবরণ",
        locationAreaLabel: "অবস্থান / এলাকা",
        estimatedCostLabel: "আনুমানিক ব্যয়",
        allocatedBudgetLabel: "বরাদ্দকৃত বাজেট",
        submitProposalBtn: "প্রস্তাব জমা দিন",
        viewProjectDetailsBtn: "প্রকল্পের বিবরণ দেখুন →",
        communityAdvisoryNote: "ℹ️ সম্প্রদায়ের অগ্রাধিকার পরামর্শমূলক।",

        signInTitle: "নাগরিক সাইন ইন",
        signUpTitle: "অ্যাকাউন্ট তৈরি করুন",
        officerPortalTitle: "অফিসার পোর্টাল",
        usernameLabel: "ব্যবহারকারীর নাম বা ইমেল",
        passwordLabel: "পাসওয়ার্ড",
        nameLabel: "পূর্ণ নাম",

        notificationsTitle: "বিজ্ঞপ্তি",
        markAllRead: "সব পড়া হয়েছে চিহ্নিত করুন",
        noNotifications: "কোনো নতুন বিজ্ঞপ্তি নেই",

        officerComplaintTitle: "নাগরিক অভিযোগ",
        originalLanguageLabel: "মূল ভাষা:",
        translateToBtn: "অনুবাদ করুন",
        showOriginalBtn: "মূল লেখা দেখুন",
        officerPreferredLangLabel: "অফিসারের পছন্দের ভাষা:",
        translatedBadge: "অনূদিত সংস্করণ",

        statusSubmitted: "জমা করা হয়েছে",
        statusUnderReview: "পর্যালোচনাধীন",
        statusAssigned: "অ্যাসাইন করা হয়েছে",
        statusInProgress: "প্রক্রিয়াধীন",
        statusResolved: "সমাধান হয়েছে",
        statusVerification: "নাগরিক যাচাইকরণ",
        statusReopened: "পুনরায় খোলা হয়েছে",
        statusClosed: "বন্ধ হয়েছে",

        errVoiceFailed: "ভয়েস রেকর্ডিং ব্যর্থ হয়েছে।",
        errLocationUnavailable: "অবস্থান পরিষেবা অনুপলব্ধ।",
        errImageUnclear: "ছবিটি স্পষ্ট নয়।",
        errAiLowConfidence: "AI আত্মবিশ্বাস কম।",
        errUploadFailed: "আপলোড ব্যর্থ হয়েছে।"
    },
    mr: {
        brandName: "निर्णय AI",
        brandSubtitle: "नागरी बुद्धिमत्ता मंच",
        navHome: "मुख्य पृष्ठ",
        navSubmit: "तक्रार नोंदवा",
        navMyGrievances: "माझ्या तक्रारी",
        navTrack: "ट्रॅक करा",
        navPublicWorks: "सार्वजनिक कामे",
        navAnalytics: "विश्लेषण",
        navDashboard: "डॅशबोर्ड",
        navLogin: "लॉगिन",
        navRegister: "नोंदणी",
        navLogout: "लॉगआउट",
        navOfficerPortal: "अधिकारी पोर्टल",

        useCurrentLocationBtn: "📍 माझे वर्तमान स्थान वापरा",
        selectLocationMapBtn: "🗺️ नकाशावर जागा निवडा",
        describeVoiceTitle: "आवाजाद्वारे वर्णन करा",
        startRecordingBtn: "🎙️ रेकॉर्डिंग सुरू करा",
        stopRecordingBtn: "⏹️ रेकॉर्डिंग थांबवा",
        uploadAudioBtn: "📁 ऑडिओ अपलोड करा",
        detailedDescriptionTitle: "सविस्तर वर्णन",
        descriptionPlaceholder: "तुमची समस्या तुमच्या शब्दात सांगा...",
        submitGrievanceBtn: "तक्रार सबमिट करा →",
        locationCapturedLabel: "स्थान मिळाले:",
        addressPlaceholder: "पत्ता, लँडमार्क, परिसराचे नाव",

        verificationPrompt: "ही समस्या खरोखर सुटली का?",
        verificationYes: "✓ होय — समस्या सुटली",
        verificationNo: "✕ नाही — तक्रार पुन्हा उघडा",
        reopenReasonPlaceholder: "समस्या का सुटली नाही ते सांगा...",
        reopenSubmitBtn: "पुन्हा उघडण्याची विनंती करा",
        reopenCancelBtn: "रद्द करा",

        proposeWorkTitle: "नवीन लहान सार्वजनिक कामाचा प्रस्ताव द्या",
        projectTitleLabel: "प्रकल्पाचे नाव",
        projectDescLabel: "प्रकल्पाचे वर्णन",
        locationAreaLabel: "स्थान / परिसर",
        estimatedCostLabel: "अंदाजित खर्च",
        allocatedBudgetLabel: "मंजूर निधी",
        submitProposalBtn: "प्रस्ताव सबमिट करा",
        viewProjectDetailsBtn: "प्रकल्पाचा तपशील पहा →",
        communityAdvisoryNote: "ℹ️ समुदाय प्राधान्य सल्लागार स्वरूपाचे आहे.",

        signInTitle: "नागरिक साइन इन",
        signUpTitle: "खाते तयार करा",
        officerPortalTitle: "अधिकारी व कर्मचारी पोर्टल",
        usernameLabel: "वापरकर्ता नाव किंवा ईमेल",
        passwordLabel: "पासवर्ड",
        nameLabel: "पूर्ण नाव",

        notificationsTitle: "सूचना",
        markAllRead: "सर्व वाचलेले म्हणून चिन्हांकित करा",
        noNotifications: "नवीन सूचना नाहीत",

        officerComplaintTitle: "नागरिक तक्रार",
        originalLanguageLabel: "मूळ भाषा:",
        translateToBtn: "अनुवाद करा",
        showOriginalBtn: "मूळ मजकूर पहा",
        officerPreferredLangLabel: "अधिकाऱ्याची पसंतीची भाषा:",
        translatedBadge: "अनूदीत आवृत्ती",

        statusSubmitted: "सादर केले",
        statusUnderReview: "पुनरावलोकनाधीन",
        statusAssigned: "नियुक्त",
        statusInProgress: "प्रगतीपथावर",
        statusResolved: "निराकृत",
        statusVerification: "नागरिक पडताळणी",
        statusReopened: "पुन्हा उघडले",
        statusClosed: "बंद केले",

        errVoiceFailed: "व्हॉइस रेकॉर्डिंग अयशस्वी झाले.",
        errLocationUnavailable: "स्थान सेवा उपलब्ध नाही.",
        errImageUnclear: "चित्र स्पष्ट नाही.",
        errAiLowConfidence: "AI आत्मविश्वास कमी आहे.",
        errUploadFailed: "अपलोड अयशस्वी झाले."
    },
    ta: {
        brandName: "நிர்ணய் AI",
        brandSubtitle: "குடிமக்கள் நுண்ணறிவு தளம்",
        navHome: "முகப்பு",
        navSubmit: "புகார் அளிக்கவும்",
        navMyGrievances: "என் புகார்கள்",
        navTrack: "டிராக்",
        navPublicWorks: "பொதுப் பணிகள்",
        navAnalytics: "பகுப்பாய்வு",
        navDashboard: "டேஷ்போர்டு",
        navLogin: "உள்நுழைவு",
        navRegister: "பதிவு",
        navLogout: "வெளியேறு",
        navOfficerPortal: "அதிகாரி போர்ட்டல்",

        useCurrentLocationBtn: "📍 எனது தற்போதைய இடத்தை பயன்படுத்தவும்",
        selectLocationMapBtn: "🗺️ வரைபடத்தில் இடத்தை தேர்ந்தெடுக்கவும்",
        describeVoiceTitle: "குரல் மூலம் விவரிக்கவும்",
        startRecordingBtn: "🎙️ பதிவைத் தொடங்கு",
        stopRecordingBtn: "⏹️ பதிவை நிறுத்து",
        uploadAudioBtn: "📁 ஆடியோ பதிவேற்றவும்",
        detailedDescriptionTitle: "விரிவான விளக்கம்",
        descriptionPlaceholder: "உங்கள் பிரச்சனையை விவரிக்கவும்...",
        submitGrievanceBtn: "புகார் சமர்ப்பிக்கவும் →",
        locationCapturedLabel: "இடம் பெறப்பட்டது:",
        addressPlaceholder: "முகவரி, அடையாளச் சின்னம்",

        verificationPrompt: "இந்த பிரச்சனை உண்மையில் தீர்க்கப்பட்டதா?",
        verificationYes: "✓ ஆம் — பிரச்சனை தீர்க்கப்பட்டது",
        verificationNo: "✕ இல்லை — புகாரை மீண்டும் திறக்கவும்",
        reopenReasonPlaceholder: "காரணத்தை குறிப்பிடவும்...",
        reopenSubmitBtn: "மீண்டும் திறக்க கோரிக்கை",
        reopenCancelBtn: "ரத்து செய்",

        proposeWorkTitle: "புதிய பொதுப் பணியை முன்மொழியவும்",
        projectTitleLabel: "திட்டத் தலைப்பு",
        projectDescLabel: "திட்ட விளக்கம்",
        locationAreaLabel: "இடம் / பகுதி",
        estimatedCostLabel: "மதிப்பிடப்பட்ட செலவு",
        allocatedBudgetLabel: "ஒதுக்கப்பட்ட நிதி",
        submitProposalBtn: "திட்டத்தை சமர்ப்பிக்கவும்",
        viewProjectDetailsBtn: "திட்ட விவரங்களைப் பார்க்கவும் →",
        communityAdvisoryNote: "ℹ️ சமூக முன்னுரிமை ஆலோசனையானது.",

        signInTitle: "குடிமக்கள் உள்நுழைவு",
        signUpTitle: "கணக்கை உருவாக்கவும்",
        officerPortalTitle: "அதிகாரி தளம்",
        usernameLabel: "பயனர்பெயர் அல்லது மின்னஞ்சல்",
        passwordLabel: "கடவுச்சொல்",
        nameLabel: "முழு பெயர்",

        notificationsTitle: "அறிவிப்புகள்",
        markAllRead: "அனைத்தும் படித்ததாகக் குறிக்கவும்",
        noNotifications: "புதிய அறிவிப்புகள் இல்லை",

        officerComplaintTitle: "குடிமக்கள் புகார்",
        originalLanguageLabel: "அசல் மொழி:",
        translateToBtn: "மொழிபெயர்க்கவும்",
        showOriginalBtn: "அசல் உரையைக் காட்டு",
        officerPreferredLangLabel: "அதிகாரியின் விருப்ப மொழி:",
        translatedBadge: "மொழிபெயர்க்கப்பட்ட பதிப்பு",

        statusSubmitted: "சமர்ப்பிக்கப்பட்டது",
        statusUnderReview: "மறுபரிசீலனையில்",
        statusAssigned: "ஒதுக்கப்பட்டது",
        statusInProgress: "செயல்பாட்டில்",
        statusResolved: "தீர்க்கப்பட்டது",
        statusVerification: "குடிமகன் சரிபார்ப்பு",
        statusReopened: "மீண்டும் திறக்கப்பட்டது",
        statusClosed: "மூடப்பட்டது",

        errVoiceFailed: "குரல் பதிவு தோல்வியடைந்தது.",
        errLocationUnavailable: "இருப்பிட சேவை கிடைக்கவில்லை.",
        errImageUnclear: "படம் தெளிவாக இல்லை.",
        errAiLowConfidence: "AI நம்பிக்கை குறைவு.",
        errUploadFailed: "பதிவேற்றம் தோல்வியடைந்தது."
    },
    te: {
        brandName: "నిర్ణయ్ AI",
        brandSubtitle: "పౌర మేధస్సు వేదిక",
        navHome: "హోమ్",
        navSubmit: "ఫిర్యాదు సమర్పించండి",
        navMyGrievances: "నా ఫిర్యాదులు",
        navTrack: "ట్రాక్",
        navPublicWorks: "పబ్లిక్ వర్క్స్",
        navAnalytics: "విశ్లేషణ",
        navDashboard: "డాష్‌బోర్డ్",
        navLogin: "లాగిన్",
        navRegister: "నమోదు",
        navLogout: "లాగ్ అవుట్",
        navOfficerPortal: "అధికారి పోర్టల్",

        useCurrentLocationBtn: "📍 నా ప్రస్తుత ప్రాంతాన్ని ఉపయోగించండి",
        selectLocationMapBtn: "🗺️ మ్యాప్‌లో ప్రాంతాన్ని ఎంచుకోండి",
        describeVoiceTitle: "వాయిస్ ద్వారా వివరించండి",
        startRecordingBtn: "🎙️ రికార్డింగ్ ప్రారంభించండి",
        stopRecordingBtn: "⏹️ రికార్డింగ్ ఆపండి",
        uploadAudioBtn: "📁 ఆడియో అప్‌లోడ్ చేయండి",
        detailedDescriptionTitle: "వివరణాత్మక వివరణ",
        descriptionPlaceholder: "మీ సమస్యను వివరించండి...",
        submitGrievanceBtn: "ఫిర్యాదు సబ్‌మిట్ చేయండి →",
        locationCapturedLabel: "ప్రాంతం సేకరించబడింది:",
        addressPlaceholder: "చిరునామా, ప్రాంతం పేరు",

        verificationPrompt: "ఈ సమస్య నిజంగా పరిష్కరించబడిందా?",
        verificationYes: "✓ అవును — సమస్య పరిష్కరించబడింది",
        verificationNo: "✕ లేదు — ఫిర్యాదును తిరిగి తెరువుము",
        reopenReasonPlaceholder: "కారణం రాయండి...",
        reopenSubmitBtn: "తిరిగి తెరిచే అభ్యర్థన",
        reopenCancelBtn: "రద్దు చేయండి",

        proposeWorkTitle: "కొత్త చిన్న పబ్లిక్ వర్క్ ప్రతిపాదించండి",
        projectTitleLabel: "ప్రాజెక్ట్ శీర్షిక",
        projectDescLabel: "ప్రాజెక్ట్ వివరణ",
        locationAreaLabel: "ప్రాంతం / ప్రదేశం",
        estimatedCostLabel: "అంచనా వ్యయం",
        allocatedBudgetLabel: "కేటాయించిన బడ్జెట్",
        submitProposalBtn: "ప్రతిపాదన సబ్‌మిట్ చేయండి",
        viewProjectDetailsBtn: "ప్రాజెక్ట్ వివరాలను చూడండి →",
        communityAdvisoryNote: "ℹ️ సమాజ ప్రాధాన్యత సలహా మాత్రమే.",

        signInTitle: "పౌర లాగిన్",
        signUpTitle: "ఖాతా సృష్టించండి",
        officerPortalTitle: "అధికారి & సిబ్బంది పోర్టల్",
        usernameLabel: "యూజర్‌నేమ్ లేదా ఈమెయిల్",
        passwordLabel: "పాస్‌వర్డ్",
        nameLabel: "పూర్తి పేరు",

        notificationsTitle: "నోటిఫికేషన్లు",
        markAllRead: "అన్నీ చదివినట్లు గుర్తించండి",
        noNotifications: "కొత్త నోటిఫికేషన్లు లేవు",

        officerComplaintTitle: "పౌర ఫిర్యాదు",
        originalLanguageLabel: "మూల భాష:",
        translateToBtn: "అనువదించండి",
        showOriginalBtn: "మూల పాఠం చూడండి",
        officerPreferredLangLabel: "అధికారి ప్రాధాన్య భాష:",
        translatedBadge: "అనువదించబడిన వర్షన్",

        statusSubmitted: "సమర్పించబడింది",
        statusUnderReview: "సమీక్షలో ఉంది",
        statusAssigned: "కేటాయించబడింది",
        statusInProgress: "ప్రగతిలో ఉంది",
        statusResolved: "పరిష్కరించబడింది",
        statusVerification: "పౌర సరిచూడటం",
        statusReopened: "తిరిగి తెరవబడింది",
        statusClosed: "మూసివేయబడింది",

        errVoiceFailed: "వాయిస్ రికార్డింగ్ విఫలమైంది.",
        errLocationUnavailable: "ప్రదేశ సేవ అందుబాటులో లేదు.",
        errImageUnclear: "చిత్రం స్పష్టంగా లేదు.",
        errAiLowConfidence: "AI నమ్మకం తక్కువగా ఉంది.",
        errUploadFailed: "అప్‌లోడ్ విఫలమైంది."
    },
    kn: {
        brandName: "ನಿರ್ಣಯ್ AI",
        brandSubtitle: "ನಾಗರಿಕ ಬುದ್ಧಿವಂತಿಕೆ ವೇದಿಕೆ",
        navHome: "ಮುಖ್ಯ ಪುಟ",
        navSubmit: "ದೂರು ಸಲ್ಲಿಸಿ",
        navMyGrievances: "ನನ್ನ ದೂರುಗಳು",
        navTrack: "ಟ್ರ್ಯಾಕ್",
        navPublicWorks: "ಸಾರ್ವಜನಿಕ ಕಾಮಗಾರಿಗಳು",
        navAnalytics: "ವಿಶ್ಲೇಷಣೆ",
        navDashboard: "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        navLogin: "ಲಾಗಿನ್",
        navRegister: "ನೋಂದಣಿ",
        navLogout: "ಲಾಗ್‌ಔಟ್",
        navOfficerPortal: "ಅಧಿಕಾರಿ ಪೋರ್ಟಲ್",

        useCurrentLocationBtn: "📍 ನನ್ನ ಪ್ರಸ್ತುತ ಸ್ಥಳ ಬಳಸಿ",
        selectLocationMapBtn: "🗺️ ನಕ್ಷೆಯಲ್ಲಿ ಸ್ಥಳ ಆಯ್ಕೆಮಾಡಿ",
        describeVoiceTitle: "ಧ್ವನಿಯ ಮೂಲಕ ವಿವರಣೆ ನೀಡಿ",
        startRecordingBtn: "🎙️ ರೆಕಾರ್ಡಿಂಗ್ ಪ್ರಾರಂಭಿಸಿ",
        stopRecordingBtn: "⏹️ ರೆಕಾರ್ಡಿಂಗ್ ನಿಲ್ಲಿಸಿ",
        uploadAudioBtn: "📁 ಆಡಿಯೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
        detailedDescriptionTitle: "ವಿವರವಾದ ವಿವರಣೆ",
        descriptionPlaceholder: "ನಿಮ್ಮ ಸಮಸ್ಯೆಯನ್ನು ವಿವರಿಸಿ...",
        submitGrievanceBtn: "ದೂರು ಸಲ್ಲಿಸಿ →",
        locationCapturedLabel: "ಸ್ಥಳ ದಾಖಲಾಗಿದೆ:",
        addressPlaceholder: "ವಿಳಾಸ, ಪ್ರದೇಶ",

        verificationPrompt: "ಈ ಸಮಸ್ಯೆ ಪರಿಹಾರವಾಗಿದೆಯೇ?",
        verificationYes: "✓ ಹೌದು — ಪರಿಹಾರವಾಗಿದೆ",
        verificationNo: "✕ ಇಲ್ಲ — ಮರುತೆರೆಯಿರಿ",
        reopenReasonPlaceholder: "ಕಾರಣವನ್ನು ಬರೆಯಿರಿ...",
        reopenSubmitBtn: "ಮರುತೆರೆಯಲು ವಿನಂತಿ",
        reopenCancelBtn: "ರದ್ದುಮಾಡಿ",

        proposeWorkTitle: "ಹೊಸ ಸಣ್ಣ ಸಾರ್ವಜನಿಕ ಕಾಮಗಾರಿ ಪ್ರಸ್ತಾಪಿಸಿ",
        projectTitleLabel: "ಯೋಜನೆಯ ಶೀರ್ಷಿಕೆ",
        projectDescLabel: "ಯೋಜನೆಯ ವಿವರಣೆ",
        locationAreaLabel: "ಸ್ಥಳ / ಪ್ರದೇಶ",
        estimatedCostLabel: "ಅಂದಾಜು ವೆಚ್ಚ",
        allocatedBudgetLabel: "ಹಂಚಿಕೆಯಾದ ಬಜೆಟ್",
        submitProposalBtn: "ಪ್ರಸ್ತಾವನೆ ಸಲ್ಲಿಸಿ",
        viewProjectDetailsBtn: "ಯೋಜನೆಯ ವಿವರಗಳನ್ನು ವೀಕ್ಷಿಸಿ →",
        communityAdvisoryNote: "ℹ️ ಸಮುದಾಯದ ಆದ್ಯತೆ ಸಲಹಾತ್ಮಕವಾಗಿದೆ.",

        signInTitle: "ನಾಗರಿಕ ಲಾಗಿನ್",
        signUpTitle: "ಖಾತೆ ರಚಿಸಿ",
        officerPortalTitle: "ಅಧಿಕಾರಿ ಪೋರ್ಟಲ್",
        usernameLabel: "ಬಳಕೆದಾರ ಹೆಸರು ಅಥವಾ ಇಮೇಲ್",
        passwordLabel: "ಪಾಸ್‌ವರ್ಡ್",
        nameLabel: "ಪೂರ್ಣ ಹೆಸರು",

        notificationsTitle: "ಸೂಚನೆಗಳು",
        markAllRead: "ಎಲ್ಲವನ್ನೂ ಓದಲಾಗಿದೆ ಎಂದು ಗುರುತಿಸಿ",
        noNotifications: "ಯಾವುದೇ ಹೊಸ ಸೂಚನೆಗಳಿಲ್ಲ",

        officerComplaintTitle: "ನಾಗರಿಕ ದೂರು",
        originalLanguageLabel: "ಮೂಲ ಭಾಷೆ:",
        translateToBtn: "ಅನುವಾದಿಸಿ",
        showOriginalBtn: "ಮೂಲ ಪಠ್ಯ ವೀಕ್ಷಿಸಿ",
        officerPreferredLangLabel: "ಅಧಿಕಾರಿಯ ಆದ್ಯತೆಯ ಭಾಷೆ:",
        translatedBadge: "ಅನುವಾದಿತ ಆವೃತ್ತಿ",

        statusSubmitted: "ಸಲ್ಲಿಸಲಾಗಿದೆ",
        statusUnderReview: "ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ",
        statusAssigned: "ನಿಯೋಜಿಸಲಾಗಿದೆ",
        statusInProgress: "ಪ್ರಗತಿಯಲ್ಲಿದೆ",
        statusResolved: "ಪರಿಹರಿಸಲಾಗಿದೆ",
        statusVerification: "ನಾಗರಿಕ ಪರಿಶೀಲನೆ",
        statusReopened: "ಮರುತೆರೆಯಲಾಗಿದೆ",
        statusClosed: "ಮುಚ್ಚಲಾಗಿದೆ",

        errVoiceFailed: "ಧ್ವನಿ ರೆಕಾರ್ಡಿಂಗ್ ವಿಫಲವಾಗಿದೆ.",
        errLocationUnavailable: "ಸ್ಥಳ ಸೇವೆ ಲಭ್ಯವಿಲ್ಲ.",
        errImageUnclear: "ಚಿತ್ರ ಸ್ಪಷ್ಟವಾಗಿಲ್ಲ.",
        errAiLowConfidence: "AI ಆತ್ಮವಿಶ್ವಾಸ ಕಡಿಮೆ ಇದೆ.",
        errUploadFailed: "ಅಪ್‌ಲೋಡ್ ವಿಫಲವಾಗಿದೆ."
    },
    ml: {
        brandName: "നിർണ്ണയ് AI",
        brandSubtitle: "പൗര ബുദ്ധി പ്ലാറ്റ്ഫോം",
        navHome: "ഹോം",
        navSubmit: "പരാതി നൽകുക",
        navMyGrievances: "എന്റെ പരാതികൾ",
        navTrack: "ട്രാക്ക് ചെയ്യുക",
        navPublicWorks: "പൊതുമരാമത്ത്",
        navAnalytics: "വിശകലനം",
        navDashboard: "ഡാഷ്‌ബോർഡ്",
        navLogin: "ലോഗിൻ",
        navRegister: "രജിസ്റ്റർ ചെയ്യുക",
        navLogout: "ലോഗ്ഔട്ട്",
        navOfficerPortal: "ഓഫീസർ പോർട്ടൽ",

        useCurrentLocationBtn: "📍 എന്റെ നിലവിലെ സ്ഥാനം ഉപയോഗിക്കുക",
        selectLocationMapBtn: "🗺️ മാപ്പിൽ സ്ഥലം തിരഞ്ഞെടുക്കുക",
        describeVoiceTitle: "ശബ്ദത്തിലൂടെ വിവരണം നൽകുക",
        startRecordingBtn: "🎙️ റെക്കോർഡിംഗ് ആരംഭിക്കുക",
        stopRecordingBtn: "⏹️ റെക്കോർഡിംഗ് നിർത്തുക",
        uploadAudioBtn: "📁 ഓഡിയോ അപ്‌ലോഡ് ചെയ്യുക",
        detailedDescriptionTitle: "വിശദമായ വിവരണം",
        descriptionPlaceholder: "നിങ്ങളുടെ പ്രശ്നം വിവരിക്കുക...",
        submitGrievanceBtn: "പരാതി സമർപ്പിക്കുക →",
        locationCapturedLabel: "സ്ഥലം രേഖപ്പെടുത്തി:",
        addressPlaceholder: "വിലാസം, സ്ഥലം",

        verificationPrompt: "ഈ പ്രശ്നം പരിഹരിച്ചോ?",
        verificationYes: "✓ അതെ — പരിഹരിച്ചു",
        verificationNo: "✕ ഇല്ല — വീണ്ടും തുറക്കുക",
        reopenReasonPlaceholder: "കാരണം എഴുതുക...",
        reopenSubmitBtn: "വീണ്ടും തുറക്കാൻ അപേക്ഷിക്കുക",
        reopenCancelBtn: "റദ്ദാക്കുക",

        proposeWorkTitle: "പുതിയ പൊതുപ്രവൃത്തി നിർദ്ദേശിക്കുക",
        projectTitleLabel: "പദ്ധതിയുടെ പേര്",
        projectDescLabel: "പദ്ധതി വിവരണം",
        locationAreaLabel: "സ്ഥലം / പ്രദേശം",
        estimatedCostLabel: "പ്രതീക്ഷിക്കുന്ന ചെലവ്",
        allocatedBudgetLabel: "അനുവദിച്ച ബജറ്റ്",
        submitProposalBtn: "നിർദ്ദേശം സമർപ്പിക്കുക",
        viewProjectDetailsBtn: "വിവരങ്ങൾ കാണുക →",
        communityAdvisoryNote: "ℹ️ മുൻഗണന ഉപദേശപരമാണ്.",

        signInTitle: "പൗര ലോഗിൻ",
        signUpTitle: "അക്കൗണ്ട് സൃഷ്ടിക്കുക",
        officerPortalTitle: "ഓഫീസർ പോർട്ടൽ",
        usernameLabel: "ഉപയോക്തൃനാമം അല്ലെങ്കിൽ ഇമെയിൽ",
        passwordLabel: "പാസ്‌വേഡ്",
        nameLabel: "പൂർണ്ണമായ പേര്",

        notificationsTitle: "അറിയിപ്പുകൾ",
        markAllRead: "എല്ലാം വായിച്ചതായി അടയാളപ്പെടുത്തുക",
        noNotifications: "പുതിയ അറിയിപ്പുകളൊന്നുമില്ല",

        officerComplaintTitle: "പൗര പരാതി",
        originalLanguageLabel: "യഥാർത്ഥ ഭാഷ:",
        translateToBtn: "തർജ്ജമ ചെയ്യുക",
        showOriginalBtn: "യഥാർത്ഥ രൂപം കാണുക",
        officerPreferredLangLabel: "ഓഫീസറുടെ മുൻഗണനാ ഭാഷ:",
        translatedBadge: "വിവർത്തനം ചെയ്ത രൂപം",

        statusSubmitted: "സമർപ്പിച്ചു",
        statusUnderReview: "അവലോകനത്തിൽ",
        statusAssigned: "നിയോഗിച്ചു",
        statusInProgress: "പുരോഗമിക്കുന്നു",
        statusResolved: "പരിഹരിച്ചു",
        statusVerification: "പൗര പരിശോധന",
        statusReopened: "വീണ്ടും തുറന്നു",
        statusClosed: "അടച്ചു",

        errVoiceFailed: "വോയ്സ് റെക്കോർഡിംഗ് പരാജയപ്പെട്ടു.",
        errLocationUnavailable: "ലൊക്കേഷൻ സേവനം ലഭ്യമല്ല.",
        errImageUnclear: "ചിത്രം വ്യക്തമല്ല.",
        errAiLowConfidence: "AI ആത്മവിശ്വാസം കുറവാണ്.",
        errUploadFailed: "അപ്‌ലോഡ് പരാജയപ്പെട്ടു."
    },
    gu: {
        brandName: "નિર્ણય AI",
        brandSubtitle: "નાગરિક ઇન્ટેલિજન્સ પ્લેટફોર્મ",
        navHome: "હોમ",
        navSubmit: "ફરિયાદ નોંધાવો",
        navMyGrievances: "મારી ફરિયાદો",
        navTrack: "ટ્રેક કરો",
        navPublicWorks: "જાહેર કામો",
        navAnalytics: "વિશ્લેષણ",
        navDashboard: "ડેશબોર્ડ",
        navLogin: "લોગિન",
        navRegister: "રજિસ્ટ્રેશન",
        navLogout: "લોગઆઉટ",
        navOfficerPortal: "અધિકારી પોર્ટલ",

        useCurrentLocationBtn: "📍 મારું વર્તમાન સ્થાન વાપરો",
        selectLocationMapBtn: "🗺️ નકશા પર સ્થાન પસંદ કરો",
        describeVoiceTitle: "અવાજ દ્વારા વર્ણન કરો",
        startRecordingBtn: "🎙️ રેકોર્ડિંગ શરૂ કરો",
        stopRecordingBtn: "⏹️ રેકોર્ડિંગ બંધ કરો",
        uploadAudioBtn: "📁 ઑડિઓ અપલોડ કરો",
        detailedDescriptionTitle: "વિગતવાર વર્ણન",
        descriptionPlaceholder: "તમારી સમસ્યા વર્ણવો...",
        submitGrievanceBtn: "ફરિયાદ સબમિટ કરો →",
        locationCapturedLabel: "સ્થાન કેપ્ચર થયું:",
        addressPlaceholder: "સરનામું, વિસ્તારનું નામ",

        verificationPrompt: "શું આ સમસ્યાનો ઉકેલ આવી ગયો?",
        verificationYes: "✓ હા — સમસ્યા ઉકેલાઈ ગઈ",
        verificationNo: "✕ ના — ફરીથી ખોલો",
        reopenReasonPlaceholder: "કારણ લખો...",
        reopenSubmitBtn: "ફરી ખોલવાની વિનંતી",
        reopenCancelBtn: "રદ કરો",

        proposeWorkTitle: "નવા નાના જાહેર કામનો પ્રસ્તાવ આપો",
        projectTitleLabel: "પ્રોજેક્ટનું શીર્ષક",
        projectDescLabel: "પ્રોજેક્ટ વર્ણન",
        locationAreaLabel: "સ્થાન / વિસ્તાર",
        estimatedCostLabel: "અંદાજિત ખર્ચ",
        allocatedBudgetLabel: "મંજૂર બજેટ",
        submitProposalBtn: "પ્રસ્તાવ સબમિટ કરો",
        viewProjectDetailsBtn: "પ્રોજેક્ટ વિગત જુઓ →",
        communityAdvisoryNote: "ℹ️ સમુદાય પ્રાથમિકતા સલાહરૂપ છે.",

        signInTitle: "નાગરિક સાઇન ઇન",
        signUpTitle: "ખાતું બનાવો",
        officerPortalTitle: "અધિકારી પોર્ટલ",
        usernameLabel: "વપરાશકર્તાનામ અથવા ઇમેઇલ",
        passwordLabel: "પાસવર્ડ",
        nameLabel: "પૂરું નામ",

        notificationsTitle: "સૂચનાઓ",
        markAllRead: "બધા વાંચેલા તરીકે માર્ક કરો",
        noNotifications: "કોઈ નવી સૂચના નથી",

        officerComplaintTitle: "નાગરિક ફરિયાદ",
        originalLanguageLabel: "મૂળ ભાષા:",
        translateToBtn: "અનુવાદ કરો",
        showOriginalBtn: "મૂળ લખાણ જુઓ",
        officerPreferredLangLabel: "અધિકારીની પસંદગીની ભાષા:",
        translatedBadge: "અનુવાદિત સંસ્કરણ",

        statusSubmitted: "સુપરત",
        statusUnderReview: "સમીક્ષા હેઠળ",
        statusAssigned: "સોંપેલ",
        statusInProgress: "પ્રગતિમાં",
        statusResolved: "ઉકેલાયેલ",
        statusVerification: "નાગરિક ચકાસણી",
        statusReopened: "ફરી ખોલ્યું",
        statusClosed: "બંધ કર્યું",

        errVoiceFailed: "વોઇસ રેકોર્ડિંગ નિષ્ફળ ગયું.",
        errLocationUnavailable: "સ્થાન સેવા અપ્રાપ્ય છે.",
        errImageUnclear: "ચિત્ર સ્પષ્ટ નથી.",
        errAiLowConfidence: "AI આત્મવિશ્વાસ ઓછો છે.",
        errUploadFailed: "અપલોડ નિષ્ફળ ગયું."
    },
    pa: {
        brandName: "ਨਿਰਣਯ AI",
        brandSubtitle: "ਨਾਗਰਿਕ ਬੁੱਧੀਮਾਨ ਪਲੇਟਫਾਰਮ",
        navHome: "ਹੋਮ",
        navSubmit: "ਸ਼ਿਕਾਇਤ ਦਰਜ ਕਰੋ",
        navMyGrievances: "ਮੇਰੀਆਂ ਸ਼ਿਕਾਇਤਾਂ",
        navTrack: "ਟ੍ਰੈਕ ਕਰੋ",
        navPublicWorks: "ਜਨਤਕ ਕੰਮ",
        navAnalytics: "ਵਿਸ਼ਲੇਸ਼ਣ",
        navDashboard: "ਡੈਸ਼ਬੋਰਡ",
        navLogin: "ਲੌਗਇਨ",
        navRegister: "ਰਜਿਸਟਰ",
        navLogout: "ਲੌਗਆਊਟ",
        navOfficerPortal: "ਅਧਿਕਾਰੀ ਪੋਰਟਲ",

        useCurrentLocationBtn: "📍 ਮੇਰੀ ਮੌਜੂਦਾ ਜਗ੍ਹਾ ਵਰਤੋਂ",
        selectLocationMapBtn: "🗺️ ਨਕਸ਼ੇ 'ਤੇ ਜਗ੍ਹਾ ਚੁਣੋ",
        describeVoiceTitle: "ਆਵਾਜ਼ ਰਾਹੀਂ ਦੱਸੋ",
        startRecordingBtn: "🎙️ ਰਿਕਾਰਡਿੰਗ ਸ਼ੁਰੂ ਕਰੋ",
        stopRecordingBtn: "⏹️ ਰਿਕਾਰਡਿੰਗ ਰੋਕੋ",
        uploadAudioBtn: "📁 ਆਡੀਓ ਅੱਪਲੋਡ ਕਰੋ",
        detailedDescriptionTitle: "ਵਿਸਥਾਰਪੂਰਵਕ ਵੇਰਵਾ",
        descriptionPlaceholder: "ਆਪਣੀ ਸਮੱਸਿਆ ਦਾ ਵੇਰਵਾ ਲਿਖੋ...",
        submitGrievanceBtn: "ਸ਼ਿਕਾਇਤ ਦਰਜ ਕਰੋ →",
        locationCapturedLabel: "ਜਗ੍ਹਾ ਦਰਜ ਹੋਈ:",
        addressPlaceholder: "ਪਤਾ, ਇਲਾਕੇ ਦਾ ਨਾਮ",

        verificationPrompt: "ਕੀ ਸਮੱਸਿਆ ਦਾ ਹੱਲ ਹੋ ਗਿਆ ਹੈ?",
        verificationYes: "✓ ਹਾਂ — ਸਮੱਸਿਆ ਹੱਲ ਹੋ ਗਈ",
        verificationNo: "✕ ਨਹੀਂ — ਦੁਬਾਰਾ ਖੋਲ੍ਹੋ",
        reopenReasonPlaceholder: "ਕੋਈ ਕਾਰਨ ਲਿਖੋ...",
        reopenSubmitBtn: "ਦੁਬਾਰਾ ਖੋਲ੍ਹਣ ਦੀ ਬੇਨਤੀ",
        reopenCancelBtn: "ਰੱਦ ਕਰੋ",

        proposeWorkTitle: "ਨਵੇਂ ਛੋਟੇ ਜਨਤਕ ਕੰਮ ਦੀ ਤਜਵੀਜ਼ ਦਿਓ",
        projectTitleLabel: "ਪ੍ਰੋਜੈਕਟ ਦਾ ਨਾਮ",
        projectDescLabel: "ਪ੍ਰੋਜੈਕਟ ਵੇਰਵਾ",
        locationAreaLabel: "ਜਗ੍ਹਾ / ਇਲਾਕਾ",
        estimatedCostLabel: "ਅਨੁਮਾਨਿਤ ਲਾਗਤ",
        allocatedBudgetLabel: "ਮਨਜ਼ੂਰ ਬਜਟ",
        submitProposalBtn: "ਤਜਵੀਜ਼ ਜਮ੍ਹਾਂ ਕਰੋ",
        viewProjectDetailsBtn: "ਵੇਰਵਾ ਦੇਖੋ →",
        communityAdvisoryNote: "ℹ️ ਭਾਈਚਾਰਕ ਤਰਜੀਹ ਸਲਾਹਕਾਰੀ ਹੈ।",

        signInTitle: "ਨਾਗਰਿਕ ਲੌਗਇਨ",
        signUpTitle: "ਖਾਤਾ ਬਣਾਓ",
        officerPortalTitle: "ਅਧਿਕਾਰੀ ਪੋਰਟਲ",
        usernameLabel: "ਯੂਜ਼ਰਨਾਮ ਜਾਂ ਈਮੇਲ",
        passwordLabel: "ਪਾਸਵਰਡ",
        nameLabel: "ਪੂਰਾ ਨਾਮ",

        notificationsTitle: "ਸੂਚਨਾਵਾਂ",
        markAllRead: "ਸਾਰੇ ਪੜ੍ਹੇ ਗਏ ਵਜੋਂ ਮਾਰਕ ਕਰੋ",
        noNotifications: "ਕੋਈ ਨਵੀਂ ਸੂਚਨਾ ਨਹੀਂ",

        officerComplaintTitle: "ਨਾਗਰਿਕ ਸ਼ਿਕਾਇਤ",
        originalLanguageLabel: "ਮੂਲ ਭਾਸ਼ਾ:",
        translateToBtn: "ਅਨੁਵਾਦ ਕਰੋ",
        showOriginalBtn: "ਮੂਲ ਲਿਖਤ ਦੇਖੋ",
        officerPreferredLangLabel: "ਅਧਿਕਾਰੀ ਦੀ ਪਸੰਦੀਦਾ ਭਾਸ਼ਾ:",
        translatedBadge: "ਅਨੁਵਾਦਿਤ ਰੂਪ",

        statusSubmitted: "ਸਪੁਰਦ",
        statusUnderReview: "ਸਮੀਖਿਆ ਹੇਠ",
        statusAssigned: "ਸੌਂਪਿਆ",
        statusInProgress: "ਪ੍ਰਗਤੀ ਅਧੀਨ",
        statusResolved: "ਹੱਲ ਕੀਤਾ",
        statusVerification: "ਨਾਗਰਿਕ ਤਸਦੀਕ",
        statusReopened: "ਮੁੜ ਖੋਲ੍ਹਿਆ",
        statusClosed: "ਬੰਦ ਕੀਤਾ",

        errVoiceFailed: "ਵਾਇਸ ਰਿਕਾਰਡਿੰਗ ਅਸਫਲ ਰਹੀ।",
        errLocationUnavailable: "ਜਗ੍ਹਾ ਸੇਵਾ ਉਪਲਬਧ ਨਹੀਂ ਹੈ।",
        errImageUnclear: "ਤਸਵੀਰ ਸਾਫ਼ ਨਹੀਂ ਹੈ।",
        errAiLowConfidence: "AI ਭਰੋਸਾ ਘੱਟ ਹੈ।",
        errUploadFailed: "ਅੱਪਲੋਡ ਅਸਫਲ ਰਿਹਾ।"
    }
};

function getCurrentLanguage() {
    return localStorage.getItem("nirnay_lang") || "en";
}

function setCurrentLanguage(langCode) {
    if (!langCode) return;
    const cleanCode = strCleanLangCode(langCode);
    localStorage.setItem("nirnay_lang", cleanCode);
    
    // Sync backend user profile preferred_language if user is logged in
    if (typeof apiUpdatePreferredLanguage === "function") {
        apiUpdatePreferredLanguage(cleanCode);
    }

    applyTranslations();
    window.dispatchEvent(new CustomEvent("languageChanged", { detail: { lang: cleanCode } }));
}

function strCleanLangCode(code) {
    if (!code) return "en";
    const str = String(code).toLowerCase().trim();
    if (NIRNAY_SUPPORTED_LANGUAGES.some(l => l.code === str)) {
        return str;
    }
    return str.split("-")[0] || "en";
}

function t(key, defaultText = "") {
    const lang = getCurrentLanguage();
    const dict = I18N_DICTIONARY[lang] || I18N_DICTIONARY["en"];
    return dict[key] || (I18N_DICTIONARY["en"] ? I18N_DICTIONARY["en"][key] : "") || defaultText || key;
}

function translateStatus(statusStr) {
    if (!statusStr) return "";
    const clean = String(statusStr).toUpperCase().replace(/ /g, "_");
    const lang = getCurrentLanguage();
    const dict = I18N_DICTIONARY[lang] || I18N_DICTIONARY["en"];

    const map = {
        SUBMITTED: dict.statusSubmitted || "Submitted",
        UNDER_REVIEW: dict.statusUnderReview || "Under Review",
        ASSIGNED: dict.statusAssigned || "Assigned",
        IN_PROGRESS: dict.statusInProgress || "In Progress",
        RESOLVED: dict.statusResolved || "Resolved",
        CLOSED: dict.statusClosed || "Closed",
        CITIZEN_VERIFICATION: dict.statusVerification || "Citizen Verification",
        REOPENED: dict.statusReopened || "Reopened"
    };

    return map[clean] || (dict.statusSubmitted ? dict.statusSubmitted : statusStr);
}

function translatePriority(priorityStr) {
    if (!priorityStr) return "";
    const clean = String(priorityStr).toUpperCase();
    const lang = getCurrentLanguage();
    if (lang === "en") return clean;
    
    const map = {
        LOW: { hi: "निम्न", or: "ନିମ୍ନ", bn: "নিম্ন", mr: "कमी", ta: "குறைந்த", te: "తక్కువ", kn: "ಕಡಿಮೆ", ml: "കുറഞ്ഞ", gu: "ઓછું", pa: "ਘੱਟ" },
        MEDIUM: { hi: "मध्यम", or: "ମଧ୍ୟମ", bn: "মাঝারি", mr: "मध्यम", ta: "நடுத்தர", te: "मध्यम", kn: "ಮಧ್ಯಮ", ml: "ഇടത്തരം", gu: "મધ્યમ", pa: "ਮੱਧਮ" },
        HIGH: { hi: "उच्च", or: "ଉଚ୍ଚ", bn: "উচ্চ", mr: "उच्च", ta: "உயர்", te: "అధిక", kn: "ಹೆಚ್ಚು", ml: "ഉയർന്ന", gu: "ઉચ્ચ", pa: "ਉੱਚ" },
        CRITICAL: { hi: "गंभीर", or: "ଗମ୍ଭୀର", bn: "জরুরি", mr: "गंभीर", ta: "முக்கியமான", te: "క్లిష్టమైన", kn: "ಸংকೀರ್ಣ", ml: "ഗുരുതരം", gu: "ગંભીર", pa: "ਨਾਜ਼ੁਕ" }
    };

    return (map[clean] && map[clean][lang]) ? map[clean][lang] : clean;
}

function getVoiceLangCode(lang) {
    const map = {
        en: "en-IN",
        hi: "hi-IN",
        or: "or-IN",
        bn: "bn-IN",
        mr: "mr-IN",
        ta: "ta-IN",
        te: "te-IN",
        kn: "kn-IN",
        ml: "ml-IN",
        gu: "gu-IN",
        pa: "pa-IN"
    };
    return map[lang] || "en-IN";
}

function applyTranslations() {
    const lang = getCurrentLanguage();
    const dict = I18N_DICTIONARY[lang] || I18N_DICTIONARY["en"];

    // 1. Data-i18n attributes
    document.querySelectorAll("[data-i18n]").forEach(el => {
        const key = el.getAttribute("data-i18n");
        if (dict[key]) {
            if (el.tagName === "INPUT" || el.tagName === "TEXTAREA") {
                el.placeholder = dict[key];
            } else {
                el.textContent = dict[key];
            }
        }
    });

    // 2. Data-i18n-ph attributes for inputs specifically
    document.querySelectorAll("[data-i18n-ph]").forEach(el => {
        const key = el.getAttribute("data-i18n-ph");
        if (dict[key]) {
            el.placeholder = dict[key];
        }
    });

    // 3. Keep all global language selector dropdowns synced to current language
    document.querySelectorAll(".nirnay-lang-select").forEach(select => {
        select.value = lang;
    });

    // 4. Update html lang attribute
    document.documentElement.lang = lang;
}

function renderLanguageSelectorHTML() {
    const currentLang = getCurrentLanguage();
    let optionsHtml = NIRNAY_SUPPORTED_LANGUAGES.map(l => {
        const symbolStr = l.script ? `[${l.script}] ` : (l.symbol ? `${l.symbol} ` : "");
        const isSelected = l.code === currentLang;
        return `<option value="${l.code}" ${isSelected ? 'selected' : ''}>${symbolStr}${l.label} (${l.name})</option>`;
    }).join("");

    return `
        <div class="nirnay-lang-wrapper" style="display: inline-flex; align-items: center; position: relative;">
            <span style="font-size: 14px; margin-right: 4px; pointer-events: none;">🌐</span>
            <select class="nirnay-lang-select" onchange="setCurrentLanguage(this.value)" aria-label="Select Language">
                ${optionsHtml}
            </select>
        </div>
    `;
}

function setupGlobalHeaderLanguageSelector() {
    // Inject global header language selector into header navbar if missing
    const navlinks = document.querySelector(".navbar .navlinks") || document.querySelector(".navlinks") || document.querySelector("nav");
    if (navlinks && !navlinks.querySelector(".nirnay-lang-select")) {
        const wrapper = document.createElement("span");
        wrapper.id = "global-lang-selector-container";
        wrapper.innerHTML = renderLanguageSelectorHTML();
        navlinks.appendChild(wrapper);
    }

    // Remove any legacy duplicate inner-form language selectors if present
    document.querySelectorAll("#languageSelect").forEach(sel => {
        if (!sel.classList.contains("nirnay-lang-select")) {
            const parent = sel.closest(".field") || sel.parentElement;
            if (parent && parent !== navlinks) {
                sel.remove();
            }
        }
    });

    applyTranslations();
}

document.addEventListener("DOMContentLoaded", () => {
    setupGlobalHeaderLanguageSelector();
});
