/*
  Portuphy Estates: website sign-up receiver (Google Apps Script)

  Setup, about 5 minutes:
  1. Create a Google Sheet named "Website leads".
  2. In the sheet: Extensions > Apps Script. Replace the code with this file and save.
  3. Set NOTIFY_EMAIL below to the inbox that should hear about each new lead (or leave it empty).
  4. Deploy > New deployment > type "Web app".
     Execute as: Me. Who has access: Anyone. Deploy, and allow the permissions it asks for.
  5. Copy the web app URL (it ends in /exec) into LEADS_ENDPOINT when building the site (see README.md).
*/
var NOTIFY_EMAIL = "";   // e.g. the Portuphy Estates inbox; empty = no email
var SHEET_NAME = "Leads";
var HEADERS = ["Received", "Name", "Email", "WhatsApp / phone", "Wants to", "Area", "Listing", "Page", "Came from", "Campaign", "Consent", "Message", "Source"];

function doPost(e) {
  var p = (e && e.parameter) || {};
  if (p.company) return ok_();                       // spam trap filled: ignore
  if (!p.email || !p.phone || p.consent !== "yes") return ok_();

  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
    if (sh.getLastRow() === 0) { sh.appendRow(HEADERS); sh.setFrozenRows(1); }
    var row = [new Date(), p.name, p.email, p.phone, p.goal, p.area, p.listing, p.page, p.referrer, p.utm, p.consent, p.message, p.source]
      .map(function (v) { return clean_(v); });
    row[0] = new Date();
    sh.appendRow(row);
  } finally {
    lock.releaseLock();
  }

  if (NOTIFY_EMAIL) {
    MailApp.sendEmail(NOTIFY_EMAIL, "New website lead: " + clean_(p.name),
      "Name: " + clean_(p.name) + "\nEmail: " + clean_(p.email) + "\nWhatsApp / phone: " + clean_(p.phone) +
      "\nWants to: " + clean_(p.goal) + "\nArea: " + clean_(p.area) + "\nListing: " + clean_(p.listing) +
      "\nPage: " + clean_(p.page) + "\nMessage: " + clean_(p.message) + "\nSource: " + clean_(p.source));
  }
  return ok_();
}

// Stops a value from being read as a spreadsheet formula, and caps its length.
function clean_(v) {
  v = String(v == null ? "" : v).slice(0, 300);
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function ok_() {
  return ContentService.createTextOutput("ok");
}
