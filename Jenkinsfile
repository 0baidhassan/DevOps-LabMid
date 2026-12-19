pipeline {
    agent { label 'fa23-bse-026-linux' }

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
    }

    triggers { pollSCM('H/2 * * * *') }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'rm -f results.xml report-output.json'
            }
        }

        stage('Environment Check') {
            steps {
                sh 'echo "Job: $JOB_NAME | Build: $BUILD_NUMBER | Agent: $NODE_NAME"'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .ci-venv
                    .ci-venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE', catchInterruptions: false) {
                    sh '.ci-venv/bin/python -m pytest -v tests/test_portal.py --junitxml=results.xml'
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    export GITHUB_REPOSITORY=0baidhassan/DevOps-LabMid
                    export GITHUB_REF_NAME="${GIT_BRANCH#origin/}"
                    export GITHUB_SHA="$(git rev-parse HEAD)"
                    export GITHUB_RUN_ID="$BUILD_NUMBER"
                    .ci-venv/bin/python make_report.py
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'results.xml,report-output.json', fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                withCredentials([string(credentialsId: 'fa23-bse-026-report-token', variable: 'REPORT_TOKEN')]) {
                    sh '''
                        set +x
                        curl --fail --silent --show-error --max-time 30 \
                            -H "Content-Type: application/json" \
                            -H "X-Report-Token: $REPORT_TOKEN" \
                            --data-binary @report-output.json \
                            http://host.docker.internal:5001/report
                    '''
                }
            }
        }
    }
}
