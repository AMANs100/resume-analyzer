document.addEventListener('DOMContentLoaded', () => {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('resume-upload');
    const fileNameDisplay = document.getElementById('file-name-display');
    const analyzeBtn = document.getElementById('analyze-btn');
    const btnText = document.querySelector('.btn-text');
    const btnSpinner = document.getElementById('btn-spinner');
    const jdInput = document.getElementById('job-description');
    
    const resultsSection = document.getElementById('results-section');
    const errorToast = document.getElementById('error-toast');

    let selectedFile = null;

    // --- Drag and Drop Logic ---
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        if (e.dataTransfer.files.length) {
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFileSelect(e.target.files[0]);
        }
    });

    function handleFileSelect(file) {
        if (file.type !== 'application/pdf') {
            showError('Please upload a valid PDF file.');
            selectedFile = null;
            fileNameDisplay.textContent = '';
            return;
        }
        selectedFile = file;
        fileNameDisplay.textContent = file.name;
    }

    // --- Analysis Logic ---
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) {
            showError('Please upload a resume first.');
            return;
        }

        const jd = jdInput.value.trim();
        if (!jd) {
            showError('Please provide a job description.');
            return;
        }

        // Prepare FormData
        const formData = new FormData();
        formData.append('resume', selectedFile);
        formData.append('job_description', jd);

        // UI State: Loading
        setLoadingState(true);
        resultsSection.classList.add('hidden');

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to analyze resume');
            }

            displayResults(data);

        } catch (error) {
            showError(error.message);
        } finally {
            setLoadingState(false);
        }
    });

    function setLoadingState(isLoading) {
        if (isLoading) {
            btnText.style.display = 'none';
            btnSpinner.style.display = 'block';
            analyzeBtn.disabled = true;
        } else {
            btnText.style.display = 'block';
            btnSpinner.style.display = 'none';
            analyzeBtn.disabled = false;
        }
    }

    function displayResults(data) {
        const pd = data.parsed_data;
        const sd = data.score_data;

        // Populate Candidate Details
        document.getElementById('res-name').textContent = pd.name || 'Not Found';
        document.getElementById('res-email').textContent = pd.email || 'Not Found';
        document.getElementById('res-phone').textContent = pd.phone || 'Not Found';

        // Populate Skills
        document.getElementById('res-matched').textContent = sd.matched_skills.length > 0 ? sd.matched_skills.join(', ') : 'None';
        document.getElementById('res-missing').textContent = sd.missing_skills.length > 0 ? sd.missing_skills.join(', ') : 'None';

        // Show Results Section
        resultsSection.classList.remove('hidden');

        // Animate Score
        animateScore(sd.match_percentage);
    }

    function animateScore(targetScore) {
        const scoreCircle = document.getElementById('score-circle');
        const scoreValue = document.getElementById('score-value');
        
        let currentScore = 0;
        const duration = 1500; // ms
        const interval = 20; // ms
        const step = targetScore / (duration / interval);
        
        let color = '#ef4444'; // danger
        if (targetScore >= 70) color = '#10b981'; // success
        else if (targetScore >= 40) color = '#f59e0b'; // warning
        else if (targetScore === 0) color = '#ef4444'; // Danger for 0%
        
        // Reset
        scoreCircle.style.background = `conic-gradient(${color} 0deg, rgba(255, 255, 255, 0.1) 0deg)`;

        const timer = setInterval(() => {
            currentScore += step;
            if (currentScore >= targetScore) {
                currentScore = targetScore;
                clearInterval(timer);
            }
            
            scoreValue.textContent = `${Math.round(currentScore)}%`;
            scoreCircle.style.background = `conic-gradient(${color} ${currentScore * 3.6}deg, rgba(255, 255, 255, 0.1) ${currentScore * 3.6}deg)`;
            scoreValue.style.color = color;
            
        }, interval);
    }

    function showError(message) {
        errorToast.textContent = message;
        errorToast.classList.remove('hidden');
        
        setTimeout(() => {
            errorToast.classList.add('hidden');
        }, 4000);
    }
});
