const samples = [
  "Summer internship open to all students! Pay ₹2,000 for guaranteed placement. Limited slots available.",
  "Company: Cedar Labs\nSoftware engineering intern, Pune. Monthly stipend ₹18,000. Shortlisted candidates will attend a technical interview. Apply at cedar.example or email jobs@cedar.example.",
  "Remote data entry operators needed. Earn huge income daily without an interview. Transfer ₹750 to activate your account.",
  "Company: Kite Studio\nJoin our design team in Chennai for a three-month internship. Submit your portfolio to design@kite.example. No registration fee.",
  "Campus ambassador positions open. Limited slots available. Message on WhatsApp only to reserve your place today.",
  "Company: Willow Analytics\nGraduate analyst, Bengaluru. Responsibilities include data analysis and preparing reports. Apply through willow.example or send your CV to careers@willow.example.",
  "Congratulations! Instant selection for a bank trainee role. Share your OTP and bank details immediately to unlock your offer letter.",
  "Company: Meadow Press\nEditorial assistant needed for summer. Visit meadow.example for details. Send your application to hiring@quickmail.example today only.",
  "Company: Copper Finch\nMarketing intern, Hyderabad. Research customer needs and prepare weekly presentations. Email your CV to team@copperfinch.example. Full description at copperfinch.example.",
  "Airport ground staff recruitment. Guaranteed job after a refundable security deposit of ₹3,500. No interview required.",
  "Weekend tutoring opportunity for final-year students. Teach maths online for two hours each Saturday. Contact the coordinator for the schedule.",
  "Company: Pixel Orchard\nJunior QA engineer. Test mobile apps and document bugs. Apply through pixelorchard.example or email jobs@pixelorchard.example for the interview schedule.",
  "Work from home packing kits. Send Rs. 999 for materials immediately. Guaranteed selection for the first 50 applicants.",
  "Company: Birch Works\nUrgent hiring for customer support. No interview required. Contact hr@birch.example for shift details.",
  "Company: River Maps\nGIS internship in Kochi. Monthly stipend ₹12,000. Submit your application at rivermaps.example. Questions welcome at hr@rivermaps.example."
];

const sampleKey = 'offerlens.remaining.v1';
let remaining = [];
try {
  remaining = JSON.parse(sessionStorage.getItem(sampleKey)) || [];
} catch {
  // Keep the rotation in memory if browser storage is unavailable.
}

document.querySelector('#example').onclick = event => {
  const form = event.currentTarget.form;
  const ad = form.elements.ad;
  if (!remaining.length) remaining = samples.slice();
  let choices = remaining.filter(text => text !== ad.value);
  if (!choices.length) choices = remaining;
  ad.value = choices[Math.floor(Math.random() * choices.length)];
  remaining = remaining.filter(text => text !== ad.value);
  try {
    sessionStorage.setItem(sampleKey, JSON.stringify(remaining));
  } catch {
    // The in-memory list still works.
  }
  form.querySelectorAll('input').forEach(field => field.value = '');
  const assessment = document.querySelector('#assessment');
  if (assessment.querySelector('.meter')) {
    assessment.innerHTML = '<h2>Risk assessment</h2><p>Click Check advertisement to assess this sample.</p>';
  }
  ad.focus();
};
