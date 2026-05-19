export const BUNDLED_SCHEMES = [
  {
    "scheme_id": "pmkisan-samman-nidhi",
    "scheme_name": "Pradhan Mantri Kisan Samman Nidhi",
    "ministry": "Ministry of Agriculture and Farmers Welfare",
    "ministry_id": "MIN_AGRI",
    "scope": "central",
    "detail_url": "https://pmkisan.gov.in/",
    "application_url": "https://pmkisan.gov.in/RegistrationFormupdated.aspx",
    "aliases": [
      "PM-Kisan",
      "PM Kisan",
      "PM Kisan Samman Nidhi"
    ],
    "benefits": "Rs.6000 per year in 3 installments of Rs.2000 directly to farmer bank account",
    "eligibility": {
      "states": [
        "all"
      ],
      "occupation_categories": [
        "farmer"
      ],
      "gender": "any",
      "annual_income_max": null,
      "caste_categories": [
        "all"
      ],
      "description": "All landholding farmer families. Excludes institutional land holders, government employees (except class IV/MTS), income taxpayers, and professionals."
    },
    "documents_required": [
      "Aadhaar Card",
      "Bank passbook",
      "Land records / Khatauni"
    ],
    "watch_target_ids": [
      "MIN_AGRI_PMKISAN",
      "APP_PMKISAN_OPEN_PORTALS"
    ],
    "source": "pmkisan.gov.in",
    "current_status": "open",
    "current_application_url": "https://pmkisan.gov.in/RegistrationFormupdated.aspx",
    "status_source_url": "https://pmkisan.gov.in/RegistrationFormupdated.aspx",
    "status_target_id": "APP_PMKISAN_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "New Farmer Registration",
      "summary": "New Farmer Registration",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "pmfby-crop-insurance",
    "scheme_name": "Pradhan Mantri Fasal Bima Yojana",
    "ministry": "Ministry of Agriculture and Farmers Welfare",
    "ministry_id": "MIN_AGRI",
    "scope": "central",
    "detail_url": "https://pmfby.gov.in/",
    "application_url": "https://pmfby.gov.in/farmerRegistrationForm",
    "aliases": [
      "PMFBY",
      "Crop Insurance",
      "Fasal Bima"
    ],
    "benefits": "Insurance cover against crop loss due to natural calamities, pests and diseases. Sum insured equal to scale of finance.",
    "eligibility": {
      "states": [
        "all"
      ],
      "occupation_categories": [
        "farmer"
      ],
      "gender": "any",
      "annual_income_max": null,
      "caste_categories": [
        "all"
      ],
      "description": "All farmers including sharecroppers and tenant farmers growing notified crops."
    },
    "documents_required": [
      "Aadhaar Card",
      "Bank passbook",
      "Land records",
      "Sowing certificate"
    ],
    "watch_target_ids": [
      "MIN_AGRI_PMKISAN",
      "APP_PMKISAN_OPEN_PORTALS"
    ],
    "source": "pmfby.gov.in",
    "current_status": "unknown",
    "current_application_url": "https://pmfby.gov.in/farmerRegistrationForm",
    "status_source_url": "https://pmfby.gov.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "kisan-credit-card",
    "scheme_name": "Kisan Credit Card",
    "ministry": "Ministry of Agriculture and Farmers Welfare",
    "ministry_id": "MIN_AGRI",
    "scope": "central",
    "detail_url": "https://www.nabard.org/content1.aspx?id=23&catid=8&mid=530",
    "application_url": "https://pmkisan.gov.in/",
    "aliases": [
      "KCC",
      "Kisan Credit"
    ],
    "benefits": "Short-term credit up to Rs.3 lakh at 4% interest per annum for crop cultivation, post-harvest, and allied activities.",
    "eligibility": {
      "states": [
        "all"
      ],
      "occupation_categories": [
        "farmer"
      ],
      "gender": "any",
      "caste_categories": [
        "all"
      ],
      "description": "Farmers, tenant farmers, sharecroppers, SHG members engaged in farming."
    },
    "documents_required": [
      "Aadhaar Card",
      "Land records",
      "Bank account details",
      "Passport photo"
    ],
    "watch_target_ids": [
      "MIN_AGRI_PMKISAN",
      "APP_PMKISAN_OPEN_PORTALS"
    ],
    "source": "nabard.org",
    "current_status": "unknown",
    "current_application_url": "https://pmkisan.gov.in/",
    "status_source_url": "https://www.nabard.org/content1.aspx?id=23&catid=8&mid=530",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "pm-kisan-maandhan",
    "scheme_name": "PM Kisan Maandhan Yojana",
    "ministry": "Ministry of Agriculture and Farmers Welfare",
    "ministry_id": "MIN_AGRI",
    "scope": "central",
    "detail_url": "https://maandhan.in/",
    "application_url": "https://maandhan.in/",
    "aliases": [
      "PM-KMY",
      "Kisan Pension"
    ],
    "benefits": "Rs.3000 per month pension after age 60 for small and marginal farmers.",
    "eligibility": {
      "states": [
        "all"
      ],
      "occupation_categories": [
        "farmer"
      ],
      "gender": "any",
      "age_min": 18,
      "age_max": 40,
      "caste_categories": [
        "all"
      ],
      "description": "Small and marginal farmers with cultivable land up to 2 hectares. Age between 18-40."
    },
    "documents_required": [
      "Aadhaar Card",
      "Bank passbook",
      "Land records"
    ],
    "watch_target_ids": [
      "MIN_AGRI_PMKISAN",
      "APP_PMKISAN_OPEN_PORTALS"
    ],
    "source": "maandhan.in",
    "current_status": "unknown",
    "current_application_url": "https://maandhan.in/",
    "status_source_url": "https://maandhan.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "nsp-pre-matric-sc-st",
    "scheme_name": "Pre-Matric Scholarship for SC/ST Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Pre Matric SC",
      "Pre Matric ST",
      "NSP Pre Matric"
    ],
    "benefits": "Scholarship to cover day scholar and hostel students from class 1 to 10. Day scholar: Rs.150-750/month. Hostel: Rs.350-1000/month plus additional allowances.",
    "eligibility": {
      "states": [
        "all"
      ],
      "caste_categories": [
        "SC",
        "ST"
      ],
      "education_levels": [
        "1st to 10th",
        "pre-matric"
      ],
      "annual_income_max": 250000,
      "gender": "any",
      "description": "SC/ST students studying in class 1-10. Family income up to Rs.2.5 lakh per annum."
    },
    "documents_required": [
      "Aadhaar Card",
      "Caste certificate",
      "Income certificate",
      "Previous marks card",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-post-matric-sc",
    "scheme_name": "Post-Matric Scholarship for SC Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Post Matric SC",
      "NSP Post Matric SC"
    ],
    "benefits": "Rs.550-1200/month maintenance allowance plus tuition fees and other charges for hostel/day scholars studying from 11th to PhD.",
    "eligibility": {
      "states": [
        "all"
      ],
      "caste_categories": [
        "SC"
      ],
      "education_levels": [
        "11th",
        "12th",
        "graduate",
        "post-graduate",
        "post-matric"
      ],
      "annual_income_max": 250000,
      "gender": "any",
      "description": "SC students studying post-class 10. Family income up to Rs.2.5 lakh per annum."
    },
    "documents_required": [
      "Aadhaar Card",
      "Caste certificate",
      "Income certificate",
      "Previous marks card",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-post-matric-st",
    "scheme_name": "Post-Matric Scholarship for ST Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Post Matric ST",
      "NSP Post Matric ST"
    ],
    "benefits": "Maintenance allowance plus full tuition fee reimbursement for ST students in post-matric courses up to PhD.",
    "eligibility": {
      "states": [
        "all"
      ],
      "caste_categories": [
        "ST"
      ],
      "education_levels": [
        "11th",
        "12th",
        "graduate",
        "post-graduate",
        "post-matric"
      ],
      "annual_income_max": 250000,
      "gender": "any",
      "description": "ST students studying post-class 10. Family income up to Rs.2.5 lakh per annum."
    },
    "documents_required": [
      "Aadhaar Card",
      "Caste certificate",
      "Income certificate",
      "Previous marks card",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-post-matric-obc",
    "scheme_name": "Post-Matric Scholarship for OBC Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Post Matric OBC",
      "NSP OBC Scholarship"
    ],
    "benefits": "Maintenance allowance and reimbursement of tuition fees for OBC students in post-matric courses.",
    "eligibility": {
      "states": [
        "all"
      ],
      "caste_categories": [
        "OBC"
      ],
      "education_levels": [
        "11th",
        "12th",
        "graduate",
        "post-graduate",
        "post-matric"
      ],
      "annual_income_max": 100000,
      "gender": "any",
      "description": "OBC students in post-matric courses. Family income up to Rs.1 lakh per annum."
    },
    "documents_required": [
      "Aadhaar Card",
      "OBC certificate",
      "Income certificate",
      "Previous marks card",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-top-class-sc",
    "scheme_name": "Central Sector Scholarship of Top Class Education for SC Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Top Class SC",
      "NSP Top Class SC"
    ],
    "benefits": "Full tuition fee + living expenses up to Rs.2.22 lakh per annum at top institutions (IITs, IIMs, NITs, etc.).",
    "eligibility": {
      "states": [
        "all"
      ],
      "caste_categories": [
        "SC"
      ],
      "education_levels": [
        "graduate",
        "post-graduate"
      ],
      "annual_income_max": 600000,
      "gender": "any",
      "description": "SC students admitted to top-notified institutions. Family income up to Rs.6 lakh per annum."
    },
    "documents_required": [
      "Aadhaar Card",
      "Caste certificate",
      "Income certificate",
      "Admission letter from notified institution",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-merit-cum-means-minority",
    "scheme_name": "Merit cum Means Scholarship for Minority Communities",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Merit cum Means",
      "Minority MCM Scholarship",
      "NSP Minority Merit"
    ],
    "benefits": "Rs.20,000 per annum for technical/professional courses. Maintenance allowance Rs.10,000 + course fee up to Rs.20,000.",
    "eligibility": {
      "states": [
        "all"
      ],
      "minority_categories": [
        "Muslim",
        "Christian",
        "Sikh",
        "Buddhist",
        "Zoroastrian",
        "Jain"
      ],
      "education_levels": [
        "graduate",
        "post-graduate"
      ],
      "annual_income_max": 250000,
      "gender": "any",
      "description": "Minority community students in technical/professional graduate or post-graduate courses. Minimum 50% marks. Income up to Rs.2.5 lakh."
    },
    "documents_required": [
      "Aadhaar Card",
      "Minority community certificate",
      "Income certificate",
      "Previous marks card",
      "Admission letter",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-pre-matric-minority",
    "scheme_name": "Pre-Matric Scholarship for Minority Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Pre Matric Minority",
      "NSP Minority Pre Matric"
    ],
    "benefits": "Rs.1000/year for class 1-5, Rs.1100/year for class 6-8, Rs.1700/year for class 9-10 plus admission/tuition fees.",
    "eligibility": {
      "states": [
        "all"
      ],
      "minority_categories": [
        "Muslim",
        "Christian",
        "Sikh",
        "Buddhist",
        "Zoroastrian",
        "Jain"
      ],
      "education_levels": [
        "1st to 10th",
        "pre-matric"
      ],
      "annual_income_max": 100000,
      "gender": "any",
      "description": "Minority community students in class 1-10. Family income up to Rs.1 lakh per annum."
    },
    "documents_required": [
      "Aadhaar Card",
      "Minority community certificate",
      "Income certificate",
      "Previous marks card",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-post-matric-minority",
    "scheme_name": "Post-Matric Scholarship for Minority Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "Post Matric Minority",
      "NSP Minority Post Matric"
    ],
    "benefits": "Maintenance allowance up to Rs.1200/month + full course fee reimbursement for minority students in post-matric courses.",
    "eligibility": {
      "states": [
        "all"
      ],
      "minority_categories": [
        "Muslim",
        "Christian",
        "Sikh",
        "Buddhist",
        "Zoroastrian",
        "Jain"
      ],
      "education_levels": [
        "11th",
        "12th",
        "graduate",
        "post-graduate",
        "post-matric"
      ],
      "annual_income_max": 200000,
      "gender": "any",
      "description": "Minority community students in class 11 and above. Family income up to Rs.2 lakh per annum."
    },
    "documents_required": [
      "Aadhaar Card",
      "Minority community certificate",
      "Income certificate",
      "Previous marks card",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-central-sector-college",
    "scheme_name": "Central Sector Scholarship for College and University Students",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "CSS",
      "Central Sector College Scholarship",
      "MHRD Scholarship"
    ],
    "benefits": "Rs.10,000 per annum for degree level and Rs.20,000 for post-graduate level.",
    "eligibility": {
      "states": [
        "all"
      ],
      "caste_categories": [
        "all"
      ],
      "education_levels": [
        "graduate",
        "post-graduate"
      ],
      "annual_income_max": 450000,
      "gender": "any",
      "description": "Students who scored above 80th percentile in class 12 board exams. Pursuing regular courses in colleges/universities. Family income up to Rs.4.5 lakh."
    },
    "documents_required": [
      "Aadhaar Card",
      "Income certificate",
      "Class 12 marksheet",
      "Enrollment proof",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "nsp-prime-minister-scholarship-central-police",
    "scheme_name": "Prime Minister's Scholarship Scheme for Central Armed Police Forces and असम Rifles",
    "ministry": "Ministry of Social Justice and Empowerment",
    "ministry_id": "MIN_SJ",
    "scope": "central",
    "detail_url": "https://scholarships.gov.in/",
    "application_url": "https://scholarships.gov.in/ApplicationForm/",
    "aliases": [
      "PMSSS",
      "PM Scholarship CAPF",
      "Wards of CAPF Scholarship"
    ],
    "benefits": "Rs.2500/month for boys and Rs.3000/month for girls pursuing professional degree courses.",
    "eligibility": {
      "states": [
        "all"
      ],
      "caste_categories": [
        "all"
      ],
      "education_levels": [
        "graduate"
      ],
      "gender": "any",
      "description": "Wards and widows of CAPF/Assam Rifles personnel (in-service or ex-service) killed/disabled in action. Also wards of ex-servicemen pursuing professional courses."
    },
    "documents_required": [
      "Aadhaar Card",
      "Service certificate of parent",
      "Income certificate",
      "Admission letter",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_SJ_NSP",
      "APP_NSP_OPEN_PORTALS"
    ],
    "source": "scholarships.gov.in",
    "current_status": "open",
    "current_application_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_source_url": "https://scholarships.gov.in/ApplicationForm/",
    "status_target_id": "APP_NSP_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Apply For Scholarship",
      "summary": "Apply For Scholarship",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "mgnregs-job-card",
    "scheme_name": "Mahatma Gandhi National Rural Employment Guarantee Scheme",
    "ministry": "Ministry of Rural Development",
    "ministry_id": "MIN_RD",
    "scope": "central",
    "detail_url": "https://nrega.nic.in/",
    "application_url": "https://nregaplus.nic.in/",
    "aliases": [
      "MNREGA",
      "MGNREGS",
      "MGNREGA",
      "Job Card"
    ],
    "benefits": "100 days of guaranteed wage employment per financial year to rural households at notified wage rates.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "any",
      "age_min": 18,
      "caste_categories": [
        "all"
      ],
      "occupation_categories": [
        "any"
      ],
      "description": "Any rural household whose adult members are willing to do unskilled manual work."
    },
    "documents_required": [
      "Aadhaar Card",
      "Bank passbook",
      "Residence proof (rural area)"
    ],
    "watch_target_ids": [
      "MIN_RURAL_MGNREGA"
    ],
    "source": "nrega.nic.in",
    "current_status": "unknown",
    "current_application_url": "https://nregaplus.nic.in/",
    "status_source_url": "https://nrega.nic.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "pmay-gramin",
    "scheme_name": "Pradhan Mantri Awaas Yojana - Gramin",
    "ministry": "Ministry of Rural Development",
    "ministry_id": "MIN_RD",
    "scope": "central",
    "detail_url": "https://pmayg.nic.in/",
    "application_url": "https://pmayg.nic.in/",
    "aliases": [
      "PMAY-G",
      "PMAY Gramin",
      "Rural Housing"
    ],
    "benefits": "Rs.1.20 lakh (plain areas) or Rs.1.30 lakh (hilly/difficult areas) for house construction. Additional Rs.12,000 for sanitation via SBM-G.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "any",
      "caste_categories": [
        "all"
      ],
      "annual_income_max": null,
      "description": "Homeless or those living in zero, one, or two-room houses with kutcha walls/roof from SECC 2011 data. Priority to SC/ST, minorities, freed bonded labour."
    },
    "documents_required": [
      "Aadhaar Card",
      "Bank passbook",
      "SECC-2011 listing proof",
      "BPL certificate"
    ],
    "watch_target_ids": [
      "MIN_RURAL_MGNREGA"
    ],
    "source": "pmayg.nic.in",
    "current_status": "unknown",
    "current_application_url": "https://pmayg.nic.in/",
    "status_source_url": "https://pmayg.nic.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "ddu-gky-skill",
    "scheme_name": "Deen Dayal Upadhyaya Grameen Kaushalya Yojana",
    "ministry": "Ministry of Rural Development",
    "ministry_id": "MIN_RD",
    "scope": "central",
    "detail_url": "https://ddugky.gov.in/",
    "application_url": "https://ddugky.gov.in/",
    "aliases": [
      "DDU-GKY",
      "Grameen Kaushalya",
      "Rural Skills"
    ],
    "benefits": "Free skill training with placement assistance. Post-placement support for 3 months.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "any",
      "age_min": 15,
      "age_max": 35,
      "caste_categories": [
        "all"
      ],
      "description": "Rural youth aged 15-35 from poor families. SC/ST/women/persons with disability up to 45 years."
    },
    "documents_required": [
      "Aadhaar Card",
      "Age proof",
      "Education certificate",
      "BPL/income certificate"
    ],
    "watch_target_ids": [
      "MIN_RURAL_MGNREGA"
    ],
    "source": "ddugky.gov.in",
    "current_status": "unknown",
    "current_application_url": "https://ddugky.gov.in/",
    "status_source_url": "https://ddugky.gov.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "nsap-old-age-pension",
    "scheme_name": "National Social Assistance Programme - Indira Gandhi National Old Age Pension",
    "ministry": "Ministry of Rural Development",
    "ministry_id": "MIN_RD",
    "scope": "central",
    "detail_url": "https://nsap.nic.in/",
    "application_url": "https://nsap.nic.in/",
    "aliases": [
      "NSAP",
      "IGNOAPS",
      "Old Age Pension"
    ],
    "benefits": "Rs.200/month for ages 60-79; Rs.500/month for age 80 and above. States may add supplementary amount.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "any",
      "age_min": 60,
      "caste_categories": [
        "all"
      ],
      "annual_income_max": null,
      "description": "BPL elderly persons aged 60 and above."
    },
    "documents_required": [
      "Aadhaar Card",
      "Age proof",
      "BPL certificate",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_RURAL_MGNREGA"
    ],
    "source": "nsap.nic.in",
    "current_status": "unknown",
    "current_application_url": "https://nsap.nic.in/",
    "status_source_url": "https://nsap.nic.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "pmmvy-maternity-benefit",
    "scheme_name": "Pradhan Mantri Matru Vandana Yojana",
    "ministry": "Ministry of Women and Child Development",
    "ministry_id": "MIN_WCD",
    "scope": "central",
    "detail_url": "https://pmmvy.wcd.gov.in/",
    "application_url": "https://pmmvy.wcd.gov.in/Account/Login",
    "aliases": [
      "PMMVY",
      "Maternity Benefit",
      "Matru Vandana"
    ],
    "benefits": "Rs.5000 in installments for first live birth. Rs.6000 for third child if girl child under Mission Shakti.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "female",
      "age_min": 19,
      "caste_categories": [
        "all"
      ],
      "annual_income_max": null,
      "description": "Pregnant and lactating women (PW&LW) for first live birth aged 19 and above. Government employees not eligible."
    },
    "documents_required": [
      "Aadhaar Card",
      "MCP card",
      "Bank passbook",
      "Husband Aadhaar (optional)"
    ],
    "watch_target_ids": [
      "MIN_WCD_PMMVY",
      "APP_PMMVY_OPEN_PORTALS"
    ],
    "source": "pmmvy.wcd.gov.in",
    "current_status": "open",
    "current_application_url": "https://pmmvy.wcd.gov.in/Account/Login",
    "status_source_url": "https://pmmvy.wcd.gov.in/Account/Login",
    "status_target_id": "APP_PMMVY_OPEN_PORTALS",
    "status_match_rule": "application_url",
    "matched_open_record": {
      "title": "Login",
      "summary": "Login",
      "detected_dates": []
    }
  },
  {
    "scheme_id": "beti-bachao-beti-padhao",
    "scheme_name": "Beti Bachao Beti Padhao",
    "ministry": "Ministry of Women and Child Development",
    "ministry_id": "MIN_WCD",
    "scope": "central",
    "detail_url": "https://wcd.nic.in/bbbp-schemes",
    "application_url": "https://wcd.nic.in/bbbp-schemes",
    "aliases": [
      "BBBP",
      "Beti Bachao"
    ],
    "benefits": "Scholarships and incentives for girl child education. Sukanya Samriddhi Account interest benefits.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "female",
      "caste_categories": [
        "all"
      ],
      "description": "Girl children from birth. Implemented in selected districts."
    },
    "documents_required": [
      "Birth certificate of girl child",
      "Aadhaar Card",
      "Bank passbook"
    ],
    "watch_target_ids": [
      "MIN_WCD_PMMVY",
      "APP_PMMVY_OPEN_PORTALS"
    ],
    "source": "wcd.nic.in",
    "current_status": "unknown",
    "current_application_url": "https://wcd.nic.in/bbbp-schemes",
    "status_source_url": "https://wcd.nic.in/bbbp-schemes",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "mission-shakti-sambal",
    "scheme_name": "Mission Shakti - SAMBAL",
    "ministry": "Ministry of Women and Child Development",
    "ministry_id": "MIN_WCD",
    "scope": "central",
    "detail_url": "https://wcd.nic.in/schemes/mission-shakti",
    "application_url": "https://wcd.nic.in/schemes/mission-shakti",
    "aliases": [
      "Mission Shakti",
      "Sambal Scheme",
      "One Stop Centre"
    ],
    "benefits": "Integrated support services for women in distress including shelter, legal aid, medical aid, psychosocial counselling.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "female",
      "caste_categories": [
        "all"
      ],
      "description": "Women affected by violence, including domestic violence. One Stop Centres available across India."
    },
    "documents_required": [
      "Any ID proof"
    ],
    "watch_target_ids": [
      "MIN_WCD_PMMVY",
      "APP_PMMVY_OPEN_PORTALS"
    ],
    "source": "wcd.nic.in",
    "current_status": "unknown",
    "current_application_url": "https://wcd.nic.in/schemes/mission-shakti",
    "status_source_url": "https://wcd.nic.in/schemes/mission-shakti",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "sukanya-samriddhi-yojana",
    "scheme_name": "Sukanya Samriddhi Yojana",
    "ministry": "Ministry of Women and Child Development",
    "ministry_id": "MIN_WCD",
    "scope": "central",
    "detail_url": "https://www.indiapost.gov.in/Financial/Pages/Content/SukanyaSamriddhiAccount.aspx",
    "application_url": "https://www.indiapost.gov.in/Financial/Pages/Content/SukanyaSamriddhiAccount.aspx",
    "aliases": [
      "SSY",
      "Sukanya Samriddhi"
    ],
    "benefits": "High interest savings account (currently 8.2% p.a.) for girl child. Tax exemption under 80C. Maturity at 21 years.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "female",
      "age_min": 0,
      "age_max": 10,
      "caste_categories": [
        "all"
      ],
      "description": "Girl child below 10 years. Opened by parent or legal guardian. Maximum 2 accounts per family."
    },
    "documents_required": [
      "Girl child birth certificate",
      "Parent Aadhaar",
      "Address proof"
    ],
    "watch_target_ids": [
      "MIN_WCD_PMMVY",
      "APP_PMMVY_OPEN_PORTALS"
    ],
    "source": "indiapost.gov.in",
    "current_status": "unknown",
    "current_application_url": "https://www.indiapost.gov.in/Financial/Pages/Content/SukanyaSamriddhiAccount.aspx",
    "status_source_url": "https://www.indiapost.gov.in/Financial/Pages/Content/SukanyaSamriddhiAccount.aspx",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "pmjay-ayushman-bharat",
    "scheme_name": "Pradhan Mantri Jan Arogya Yojana",
    "ministry": "Ministry of Health and Family Welfare",
    "ministry_id": "MIN_HEALTH",
    "scope": "central",
    "detail_url": "https://pmjay.gov.in/",
    "application_url": "https://beneficiary.nha.gov.in/",
    "aliases": [
      "PM-JAY",
      "Ayushman Bharat",
      "PMJAY",
      "AB-PMJAY",
      "Ayushman Card"
    ],
    "benefits": "Health cover of Rs.5 lakh per family per year for secondary and tertiary hospitalization at empanelled hospitals.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "any",
      "caste_categories": [
        "all"
      ],
      "annual_income_max": null,
      "description": "Families listed in SECC-2011 data (rural deprivation + urban occupational criteria). Also includes Central/State Government employees under CAPF."
    },
    "documents_required": [
      "Aadhaar Card",
      "PMJAY e-card or ration card",
      "Mobile number"
    ],
    "watch_target_ids": [
      "MIN_HEALTH_PMJAY"
    ],
    "source": "pmjay.gov.in",
    "current_status": "unknown",
    "current_application_url": "https://beneficiary.nha.gov.in/",
    "status_source_url": "https://pmjay.gov.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "jan-aushadhi-scheme",
    "scheme_name": "Pradhan Mantri Bhartiya Janaushadhi Pariyojana",
    "ministry": "Ministry of Health and Family Welfare",
    "ministry_id": "MIN_HEALTH",
    "scope": "central",
    "detail_url": "https://janaushadhi.gov.in/",
    "application_url": "https://janaushadhi.gov.in/",
    "aliases": [
      "Jan Aushadhi",
      "PMBJP",
      "Generic Medicines"
    ],
    "benefits": "Quality generic medicines at 50-90% cheaper than market price through 14,000+ Jan Aushadhi Kendras.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "any",
      "caste_categories": [
        "all"
      ],
      "description": "All citizens. No specific income or caste criteria. Simply visit the nearest Jan Aushadhi Kendra."
    },
    "documents_required": [
      "Doctor prescription"
    ],
    "watch_target_ids": [
      "MIN_HEALTH_PMJAY"
    ],
    "source": "janaushadhi.gov.in",
    "current_status": "unknown",
    "current_application_url": "https://janaushadhi.gov.in/",
    "status_source_url": "https://janaushadhi.gov.in/",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "jssk-maternal-child",
    "scheme_name": "Janani Shishu Suraksha Karyakram",
    "ministry": "Ministry of Health and Family Welfare",
    "ministry_id": "MIN_HEALTH",
    "scope": "central",
    "detail_url": "https://nhm.gov.in/index1.php?lang=1&level=3&sublinkid=842&lid=308",
    "application_url": "https://nhm.gov.in/",
    "aliases": [
      "JSSK",
      "Janani Shishu Suraksha"
    ],
    "benefits": "Free delivery including caesarean, free treatment for sick newborn, free drugs, free diagnostics, free blood, free transport, free diet.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "female",
      "caste_categories": [
        "all"
      ],
      "description": "All pregnant women delivering in government health facilities. All sick newborns up to 30 days after birth."
    },
    "documents_required": [
      "Any ID proof",
      "MCP card if available"
    ],
    "watch_target_ids": [
      "MIN_HEALTH_PMJAY"
    ],
    "source": "nhm.gov.in",
    "current_status": "unknown",
    "current_application_url": "https://nhm.gov.in/",
    "status_source_url": "https://nhm.gov.in/index1.php?lang=1&level=3&sublinkid=842&lid=308",
    "status_target_id": null,
    "status_match_rule": null
  },
  {
    "scheme_id": "pm-national-dialysis-programme",
    "scheme_name": "Pradhan Mantri National Dialysis Programme",
    "ministry": "Ministry of Health and Family Welfare",
    "ministry_id": "MIN_HEALTH",
    "scope": "central",
    "detail_url": "https://nhm.gov.in/",
    "application_url": "https://nhm.gov.in/",
    "aliases": [
      "PMNDP",
      "National Dialysis",
      "Free Dialysis"
    ],
    "benefits": "Free dialysis services to patients of Chronic Kidney Disease at government hospitals under PPP mode.",
    "eligibility": {
      "states": [
        "all"
      ],
      "gender": "any",
      "annual_income_max": null,
      "caste_categories": [
        "all"
      ],
      "description": "BPL/poor patients with Chronic Kidney Disease requiring dialysis."
    },
    "documents_required": [
      "Aadhaar Card",
      "Medical prescription/referral",
      "BPL certificate or income proof"
    ],
    "watch_target_ids": [
      "MIN_HEALTH_PMJAY"
    ],
    "source": "nhm.gov.in",
    "current_status": "unknown",
    "current_application_url": "https://nhm.gov.in/",
    "status_source_url": "https://nhm.gov.in/",
    "status_target_id": null,
    "status_match_rule": null
  }
];
