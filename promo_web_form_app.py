from flask import Flask, request, render_template_string
import csv
import os
from datetime import datetime

app = Flask(__name__)

CSV_FILE = "form_responses.csv"

HTML = """
<!doctype html>
<html>
<head>
  <title>Promo Submission Form</title>
  <script src="https://cdn.jsdelivr.net/npm/handsontable@13.0.0/dist/handsontable.full.min.js"></script>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/handsontable@13.0.0/dist/handsontable.full.min.css">

  <style>
    body { font-family: Arial; padding: 30px; background:#f7f7f7; }
    .container { background:white; padding:20px; border-radius:10px; max-width:1000px; margin:auto; }
    #grid { margin-top:20px; }
    button { margin-top:20px; padding:10px 15px; }
    select, input { margin-bottom:10px; padding:6px; }
  </style>
</head>
<body>
<div class="container">
  <h2>Promo Submission Form</h2>

  <label>Name:</label><br>
  <input type="text" id="name"><br>

  <label>Email:</label><br>
  <input type="text" id="email"><br>

  <h3>Promo Period</h3>

  <label>Period Type:</label><br>
  <select id="period_type" onchange="togglePeriodOptions()">
    <option value="">Select</option>
    <option value="Monthly">Monthly</option>
    <option value="Weekly">Weekly (A/B)</option>
  </select><br>

  <div id="monthly_option" style="display:none;">
    <label>Select Month:</label><br>
    <select id="month">
      <option value="">Select Month</option>
      <option>January</option>
      <option>February</option>
      <option>March</option>
      <option>April</option>
      <option>May</option>
      <option>June</option>
      <option>July</option>
      <option>August</option>
      <option>September</option>
      <option>October</option>
      <option>November</option>
      <option>December</option>
    </select><br>
  </div>

  <div id="weekly_option" style="display:none;">
    <label>Select Period:</label><br>
    <select id="week_period">
      <option value="">Select Period</option>
      <option value="A">Period A</option>
      <option value="B">Period B</option>
    </select><br>
  </div>

  <h3>Paste Excel Data Below:</h3>
  <div id="grid"></div>

  <button onclick="submitForm()">Submit</button>
</div>

<script>
  function togglePeriodOptions() {
    const type = document.getElementById('period_type').value;
    document.getElementById('monthly_option').style.display = type === 'Monthly' ? 'block' : 'none';
    document.getElementById('weekly_option').style.display = type === 'Weekly' ? 'block' : 'none';
  }

  const container = document.getElementById('grid');

  const hot = new Handsontable(container, {
    data: [],
    rowHeaders: true,
    colHeaders: [
      'UPC','Brand','Description','Size','Pack','Distributor','Dist Item #','Unit Cost','Promo SRP','OI %','MCB %','Scan $'
    ],
    columns: [
      {},{},{},{},{},{},{},{type:'numeric'},{type:'numeric'},{},{},{}
    ],
    minRows: 10,
    minCols: 12,
    licenseKey: 'non-commercial-and-evaluation'
  });

  function submitForm() {
    const data = hot.getData();

    fetch('/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: document.getElementById('name').value,
        email: document.getElementById('email').value,
        period_type: document.getElementById('period_type').value,
        month: document.getElementById('month').value,
        week_period: document.getElementById('week_period').value,
        table: data
      })
    }).then(() => alert('Submitted!'));
  }
</script>

</body>
</html>
"""


def ensure_csv_exists():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp","name","email","period_type","month","week_period",
                "UPC","Brand","Description","Size","Pack","Distributor","DistItem",
                "UnitCost","PromoSRP","OI","MCB","Scan"
            ])


@app.route("/")
def form():
    return render_template_string(HTML)


@app.route("/submit", methods=["POST"])
def submit():
    ensure_csv_exists()

    data = request.json

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        for row in data.get("table", []):
            if any(row):
                writer.writerow([
                    datetime.now().isoformat(),
                    data.get("name"),
                    data.get("email"),
                    data.get("period_type"),
                    data.get("month"),
                    data.get("week_period"),
                    *row
                ])

    return "OK"


if __name__ == "__main__":
    ensure_csv_exists()
    app.run(debug=True)
