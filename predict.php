<?php

$result = [];
$apiError = "";

function callJsonApi(string $url, ?array $payload = null): array {
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, 10);

    if ($payload !== null) {
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($payload));
        curl_setopt($ch, CURLOPT_HTTPHEADER, ['Content-Type: application/json']);
    }

    $response = curl_exec($ch);
    $error = curl_error($ch);
    $statusCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);

    if (!empty($error)) {
        return ['error' => 'Cannot connect to API: ' . $error];
    }

    $decoded = json_decode($response, true);
    if (!is_array($decoded)) {
        return ['error' => 'Invalid response from API.'];
    }

    if ($statusCode >= 400) {
        return ['error' => $decoded['error'] ?? 'API error'];
    }

    return $decoded;
}

if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $data = [
        "age" => $_POST['age'] ?? '',
        "job_role" => $_POST['job_role'] ?? '',
        "monthly_income" => $_POST['monthly_income'] ?? '',
        "years_at_company" => $_POST['years_at_company'] ?? '',
        "work_life_balance" => $_POST['work_life_balance'] ?? '',
        "job_satisfaction" => $_POST['job_satisfaction'] ?? '',
        "job_involvement" => $_POST['job_involvement'] ?? '',
        "environment_satisfaction" => $_POST['environment_satisfaction'] ?? '',
        "overtime" => $_POST['overtime'] ?? '',
        "distance_from_home" => $_POST['distance_from_home'] ?? '',
        "years_since_last_promotion" => $_POST['years_since_last_promotion'] ?? ''
    ];

    $result = callJsonApi("http://127.0.0.1:5000/predict", $data);
    if (!empty($result['error'])) {
        $apiError = $result['error'];
    }
}

?>

<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Employee Attrition Prediction</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

<div class="page-wrap">
    <div class="hospital-card">
        <div class="card-head">
            <h1>Employee Attrition Predictor</h1>
            <p>Complete the assessment form below to estimate attrition risk.</p>
            <a href="index.php" class="back-link" aria-label="Back to Introduction" title="Back to Introduction">&larr;</a>
        </div>

        <form method="POST" class="symptoms-form" id="assessment-form">
        <div class="form-group">
            <label for="age">Age</label>
            <input type="number" id="age" name="age" min="18" max="70" required>
        </div>

        <div class="form-group">
            <label for="job_role">Job Role</label>
            <select id="job_role" name="job_role" required>
                <option value="">Select...</option>
                <option value="Accountant">Accountant</option>
                <option value="Analyst">Analyst</option>
                <option value="Customer Service Rep">Customer Service Rep</option>
                <option value="Developer">Developer</option>
                <option value="HR Specialist">HR Specialist</option>
                <option value="IT Support">IT Support</option>
                <option value="Manager">Manager</option>
                <option value="Operations Associate">Operations Associate</option>
                <option value="Sales Executive">Sales Executive</option>
                <option value="Team Leader">Team Leader</option>
            </select>
        </div>

        <div class="form-group">
            <label for="monthly_income">Monthly Income (PHP)</label>
            <input type="text" id="monthly_income" name="monthly_income" placeholder="e.g. 25000 or 25,000" required>
        </div>

        <div class="form-group">
            <label for="years_at_company">Years at Company</label>
            <input type="number" id="years_at_company" name="years_at_company" min="0" max="50" required>
        </div>

        <div class="form-group">
            <label for="work_life_balance">Work-Life Balance (1-4)</label>
            <select id="work_life_balance" name="work_life_balance" required>
                <option value="">Select...</option>
                <option value="1">1 - Poor</option>
                <option value="2">2 - Fair</option>
                <option value="3">3 - Good</option>
                <option value="4">4 - Excellent</option>
            </select>
        </div>

        <div class="form-group">
            <label for="job_satisfaction">Job Satisfaction (1-4)</label>
            <select id="job_satisfaction" name="job_satisfaction" required>
                <option value="">Select...</option>
                <option value="1">1 - Low</option>
                <option value="2">2 - Fair</option>
                <option value="3">3 - Good</option>
                <option value="4">4 - Very High</option>
            </select>
        </div>

        <div class="form-group">
            <label for="job_involvement">Job Involvement (1-4)</label>
            <select id="job_involvement" name="job_involvement" required>
                <option value="">Select...</option>
                <option value="1">1 - Low</option>
                <option value="2">2 - Fair</option>
                <option value="3">3 - Good</option>
                <option value="4">4 - High</option>
            </select>
        </div>

        <div class="form-group">
            <label for="environment_satisfaction">Environment Satisfaction (1-4)</label>
            <select id="environment_satisfaction" name="environment_satisfaction" required>
                <option value="">Select...</option>
                <option value="1">1 - Low</option>
                <option value="2">2 - Fair</option>
                <option value="3">3 - Good</option>
                <option value="4">4 - Very High</option>
            </select>
        </div>

        <div class="form-group">
            <label for="overtime">Overtime</label>
            <select id="overtime" name="overtime" required>
                <option value="">Select...</option>
                <option value="Yes">Yes</option>
                <option value="No">No</option>
            </select>
        </div>

        <div class="form-group">
            <label for="distance_from_home">Distance From Home (km)</label>
            <input type="number" id="distance_from_home" name="distance_from_home" min="0" max="100" required>
        </div>

        <div class="form-group">
            <label for="years_since_last_promotion">Years Since Last Promotion</label>
            <input type="number" id="years_since_last_promotion" name="years_since_last_promotion" min="0" max="50" required>
        </div>

        <button type="submit">Predict Attrition</button>
        </form>
    </div>
</div>

<?php if (!empty($apiError)): ?>
    <div class="api-error-wrap">
        <div class="api-error-card">
            <strong>Error:</strong> <?php echo htmlspecialchars($apiError); ?>
        </div>
    </div>
<?php endif; ?>

<?php if (!empty($result) && !empty($result['prediction'])): ?>
    <?php $modalClass = (strpos($result['prediction'], 'High Attrition Risk') !== false) ? 'status-attrition' : 'status-retained'; ?>
    <div class="modal-overlay show" id="resultModal">
        <div class="result-modal <?php echo $modalClass; ?>">
            <button class="close-btn" type="button" onclick="document.getElementById('resultModal').style.display='none';">&times;</button>
            <h2>Prediction Result</h2>

            <p class="prediction-text">
                Prediction: <strong><?php echo htmlspecialchars($result['prediction']); ?></strong>
            </p>

            <p class="recommendation-text"><?php echo htmlspecialchars($result['recommendation']); ?></p>

            <div class="probability-grid">
                <div class="prob-item">
                    <span>Probability of Staying</span>
                    <strong><?php echo number_format($result['probability_stay'] * 100, 1); ?>%</strong>
                </div>
                <div class="prob-item">
                    <span>Probability of Leaving</span>
                    <strong><?php echo number_format($result['probability_leave'] * 100, 1); ?>%</strong>
                </div>
            </div>
        </div>
    </div>
<?php endif; ?>

</body>
</html>
