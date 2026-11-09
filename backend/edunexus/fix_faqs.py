from admissions.models import FAQ

DELETE = [2, 3, 11, 20, 24, 25, 26, 48]

# Shown on the public FAQ page; everything else is chatbot-only
SHOW = {1, 5, 6, 9, 10, 16, 19, 27, 31, 36, 39, 45, 46, 47, 50, 51, 52, 53, 54, 55}

ANSWERS = {
    1: "You can apply online through the EduNexus portal, so no visit to the school is needed. Create an account, log in, fill in the admission form and attach the parent's CNIC and the child's birth certificate. Your application is then checked automatically.",
    4: "The form asks for the student's date of birth and the parent's CNIC number. You also attach a photo of the parent's CNIC and a photo of the student's birth certificate.",
    5: "You need a photo of the parent's CNIC (front side) and a photo of the student's birth certificate. Both are uploaded in the admission form.",
    6: "Attach the CNIC and birth certificate photos in the admission form when you apply. To add or replace a document later, open your application and click Upload / Replace Documents.",
    7: "The portal reads the text on your uploaded document using OCR (text recognition) and checks details such as the CNIC number and the date of birth against what you entered in your application.",
    8: "If the document cannot be read or is the wrong type, it is marked Not Verified and you can upload a clearer photo. If the details do not match your application, it goes to Manual Review so school staff can check it.",
    10: "Log in and open your application from the dashboard. It shows the current status and the result for each document.",
    12: "Check your application page in the portal at any time. Statuses update automatically after your documents are checked and when school staff review them.",
    13: "The EduNexus Campus Assistant is a chatbot that answers common questions about admission, documents, fees and timings, using answers prepared by the school.",
    14: "The chatbot page is available after you log in to the portal.",
    15: "Please send your question through the Contact page and the school office will reply.",
    31: "Use the Contact page on the portal to send an inquiry, or visit the school office during office hours.",
    43: "You submit the form and attach the parent's CNIC and the child's birth certificate. The system checks them automatically, and school staff review anything that needs a manual check before the final decision.",
    44: "The portal shows your application and documents only to you and to authorised school staff.",
    47: "Admissions are open throughout the year, so there is no deadline. You can apply at any time, including after the academic session has started, through the portal.",
}

KEYWORDS = {
    1: "apply enroll enrol registration process steps portal account online in person",
    4: "form fields details information fill needed",
    5: "papers paperwork documents certificate cnic required needed",
    6: "attach submit send photo picture image upload",
    7: "ocr automatic check how verified verify",
    8: "wrong incorrect incomplete blurry mistake error",
    9: "confirmed final decision accepted approved",
    10: "track tracking progress result",
    12: "notification email sms updates notify",
    13: "chatbot assistant bot ai who",
    14: "login log account chatbot",
    15: "cannot answer unknown not found help support",
    16: "age old years minimum eligible",
    17: "younger under below age three",
    18: "classes playgroup nursery kg levels grades",
    19: "tuition monthly fee cost price pay",
    22: "pay payment method bank online challan",
    27: "timing hours start finish end open school time",
    28: "saturday sunday weekend holiday",
    29: "holidays vacation eid summer winter break",
    30: "summer vacation holidays june july",
    31: "contact phone email call number address office reach",
    32: "office timing hours",
    33: "help assist support guidance",
    34: "how long time wait minutes duration process processed processing",
    35: "means meaning mean status badge",
    36: "means meaning mean status badge not verified",
    37: "means meaning mean status badge rejected reject",
    38: "means meaning mean status badge checking",
    39: "means meaning mean status badge requires manual review",
    40: "format jpg png pdf size mb image photo",
    41: "replace change edit delete reupload again wrong",
    42: "cnic number mismatch wrong different not matching",
    43: "evaluate evaluation process processed steps",
    44: "safe security privacy secure private data",
    45: "bus van pickup drop transport",
    46: "discount sibling siblings scholarship concession brother sister",
    47: "till when deadline last date close closing apply session started mid-session late open",
    49: "registration register fee charges",
    50: "fees admission registration charges cost how much",
    51: "uniform dress clothes wear",
    52: "curriculum syllabus books course study",
    53: "language english medium urdu",
    54: "class size strength ratio students teacher children",
    55: "come see visit tour before applying looking around hours",
}

FAQ.objects.filter(id__in=DELETE).delete()

for faq in FAQ.objects.all():
    if faq.id in ANSWERS:
        faq.answer = ANSWERS[faq.id]
    if faq.id in KEYWORDS:
        faq.keywords = KEYWORDS[faq.id]
    faq.show_on_site = faq.id in SHOW
    faq.save()

print("Done. FAQs now:", FAQ.objects.count(), "| shown on site:", FAQ.objects.filter(show_on_site=True).count())