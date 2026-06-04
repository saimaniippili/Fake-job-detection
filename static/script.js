document.addEventListener('DOMContentLoaded', () => {
    // Tabs logic
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.add('hidden'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            const target = document.getElementById(btn.dataset.target);
            target.classList.remove('hidden');
            target.classList.add('active');

            if(btn.dataset.target === 'dashboard-tab') {
                loadDashboard();
            }
        });
    });

    // Analyzer Logic
    const modelSelect = document.getElementById('model-select');
    const analyzeBtn = document.getElementById('analyze-btn');
    const jobInput = document.getElementById('job-input');
    const compWeb = document.getElementById('company-website');
    const compEmail = document.getElementById('company-email');
    const resultsPanel = document.getElementById('results-panel');
    
    // Fetch models on load
    fetch('/api/models')
        .then(res => res.json())
        .then(data => {
            if (data.models && data.models.length > 0) {
                modelSelect.innerHTML = '';
                data.models.forEach(model => {
                    const option = document.createElement('option');
                    option.value = model; option.textContent = model;
                    if(model === 'llama3:8b') option.selected = true;
                    modelSelect.appendChild(option);
                });
            }
        });

    analyzeBtn.addEventListener('click', async () => {
        const text = jobInput.value.trim();
        if (!text) { alert("Please paste a job description."); return; }

        analyzeBtn.disabled = true;
        document.querySelector('#analyze-btn .btn-text').textContent = "Analyzing...";
        document.querySelector('#analyze-btn .loader').classList.remove('hidden');
        resultsPanel.classList.add('hidden');
        
        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    job_text: text,
                    company_website: compWeb.value.trim(),
                    company_email: compEmail.value.trim(),
                    model: modelSelect.value
                })
            });

            if (!response.ok) throw new Error("Server error");
            const data = await response.json();

            document.getElementById('prediction-badge').textContent = data.prediction;
            document.getElementById('prediction-badge').className = 'badge ' + data.prediction.toLowerCase();
            document.getElementById('final-risk-score').textContent = data.final_risk_score;
            document.getElementById('risk-score').textContent = data.risk_level;
            
            document.getElementById('ml-confidence').textContent = data.ml_confidence + '%';
            document.getElementById('grammar-score').textContent = data.grammar_score + '/100';
            document.getElementById('domain-verified').textContent = data.domain_verified === null ? 'N/A' : (data.domain_verified ? 'Yes' : 'No');
            document.getElementById('email-verified').textContent = data.email_verified === null ? 'N/A' : (data.email_verified ? 'Yes' : 'No');
            document.getElementById('scam-patterns').textContent = data.scam_patterns_found + ' Found';
            
            const redFlagsContainer = document.getElementById('red-flags-container');
            const redFlagsList = document.getElementById('red-flags-list');
            if (data.detailed_red_flags && data.detailed_red_flags.length > 0) {
                redFlagsList.innerHTML = '';
                data.detailed_red_flags.forEach(flag => {
                    const li = document.createElement('li');
                    li.textContent = flag;
                    redFlagsList.appendChild(li);
                });
                redFlagsContainer.style.display = 'block';
            } else {
                redFlagsContainer.style.display = 'none';
            }
            
            document.getElementById('explanation-text').textContent = data.explanation;
            resultsPanel.classList.remove('hidden');
            
        } catch (error) {
            alert("Error: " + error.message);
        } finally {
            analyzeBtn.disabled = false;
            document.querySelector('#analyze-btn .btn-text').textContent = "Analyze Job Posting";
            document.querySelector('#analyze-btn .loader').classList.add('hidden');
        }
    });

    // Resume Match Logic
    const matchBtn = document.getElementById('match-btn');
    matchBtn.addEventListener('click', async () => {
        const jText = document.getElementById('resume-job-input').value.trim();
        const rText = document.getElementById('resume-text-input').value.trim();
        if(!jText || !rText) return alert("Please enter both job and resume texts.");

        matchBtn.textContent = "Calculating...";
        try {
            const res = await fetch('/api/match_resume', {
                method: 'POST',
                headers:{'Content-Type':'application/json'},
                body: JSON.stringify({job_text: jText, resume_text: rText})
            });
            const data = await res.json();
            
            document.getElementById('match-result').classList.remove('hidden');
            document.getElementById('match-score-val').textContent = data.match_score;
            document.getElementById('progress-bar-fill').style.width = data.match_score + '%';
        } catch(e) {
            alert(e);
        } finally {
            matchBtn.textContent = "Calculate Match Score";
        }
    });

    // Dashboard Logic
    let chartsRendered = false;
    let chart1, chart2;
    async function loadDashboard() {
        try {
            const res = await fetch('/api/analytics');
            const data = await res.json();
            
            document.getElementById('dash-total').textContent = data.total;
            document.getElementById('dash-fake').textContent = data.fake;
            document.getElementById('dash-real').textContent = data.real;

            if(chartsRendered) {
                chart1.data.datasets[0].data = [data.real, data.fake];
                chart1.update();
                chart2.data.datasets[0].data = [data.risk_levels.Low, data.risk_levels.Medium, data.risk_levels.High];
                chart2.update();
                return;
            }

            const ctx1 = document.getElementById('realFakeChart').getContext('2d');
            chart1 = new Chart(ctx1, {
                type: 'doughnut',
                data: {
                    labels: ['Real', 'Fake'],
                    datasets: [{
                        data: [data.real, data.fake],
                        backgroundColor: ['#10b981', '#ef4444'],
                        borderWidth: 0
                    }]
                },
                options: { plugins: { title: {display:true, text:'Real vs Fake Distribution', color:'white'} }, color:'white' }
            });

            const ctx2 = document.getElementById('riskChart').getContext('2d');
            chart2 = new Chart(ctx2, {
                type: 'bar',
                data: {
                    labels: ['Low Risk', 'Medium Risk', 'High Risk'],
                    datasets: [{
                        label: 'Number of Jobs',
                        data: [data.risk_levels.Low, data.risk_levels.Medium, data.risk_levels.High],
                        backgroundColor: ['#10b981', '#fbbf24', '#ef4444']
                    }]
                },
                options: { 
                    plugins: { title: {display:true, text:'Risk Level Distribution', color:'white'}, legend:{display:false} },
                    scales: { y: {ticks:{color:'white'}}, x: {ticks:{color:'white'}} },
                    color:'white'
                }
            });
            chartsRendered = true;
        } catch(e) {
            console.error(e);
        }
    }
});
