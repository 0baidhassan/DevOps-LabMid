pipeline {
    agent { label 'fa23-bse-026-linux' }

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        timestamps()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        IMAGE_REPO = 'fa23-bse-026-portal'
        GITHUB_REPOSITORY = '0baidhassan/DevOps-LabTerminal'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm

                script {
                    env.GITHUB_SHA = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()

                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${env.GITHUB_SHA.take(12)}"

                    // Keep test container names unique across Jenkins jobs.
                    def runKey = sh(
                        script: 'printf %s "$BUILD_TAG" | sha256sum | cut -c1-16',
                        returnStdout: true
                    ).trim()

                    env.DOCKER_TEST_CONTAINER = "portal-docker-test-${runKey}"
                    env.COMPOSE_TEST_CONTAINER = "portal-compose-test-${runKey}"
                    env.TEST_PROJECT = "portal-ci-${runKey}"
                }

                sh '''
                    rm -f results.xml report-output.json
                    mkdir -p ci-results
                    rm -f ci-results/docker.xml ci-results/compose.xml
                '''
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Job: $JOB_NAME | Build: $BUILD_NUMBER | Agent: $NODE_NAME"
                    whoami
                    docker version
                    docker compose version
                    docker compose --profile test config --quiet
                '''
            }
        }

        stage('Build Image') {
            steps {
                sh 'docker build -t "$IMAGE_REPO:$IMAGE_TAG" .'
            }
        }

        stage('Docker Tests') {
            steps {
                catchError(
                    buildResult: 'FAILURE',
                    stageResult: 'FAILURE',
                    catchInterruptions: false
                ) {
                    sh '''
                        docker create --name "$DOCKER_TEST_CONTAINER" \
                            "$IMAGE_REPO:$IMAGE_TAG" \
                            python -m pytest -v tests/test_portal.py \
                            --junitxml=/tmp/docker-results.xml

                        docker start -a "$DOCKER_TEST_CONTAINER" || true
                        test_exit=$(docker inspect -f '{{.State.ExitCode}}' "$DOCKER_TEST_CONTAINER")
                        docker cp "$DOCKER_TEST_CONTAINER:/tmp/docker-results.xml" ci-results/docker.xml
                        exit "$test_exit"
                    '''
                    junit 'ci-results/docker.xml'
                }
            }
            post {
                failure {
                    script {
                        if (fileExists('ci-results/docker.xml')) {
                            junit 'ci-results/docker.xml'
                        }
                    }
                }
            }
        }

        stage('Compose Tests') {
            steps {
                catchError(
                    buildResult: 'FAILURE',
                    stageResult: 'FAILURE',
                    catchInterruptions: false
                ) {
                    sh '''
                        test_exit=0
                        docker compose -p "$TEST_PROJECT" --profile test run \
                            --no-deps -T --name "$COMPOSE_TEST_CONTAINER" \
                            tests python -m pytest -v tests/test_portal.py \
                            --junitxml=/tmp/compose-results.xml || test_exit=$?

                        docker cp "$COMPOSE_TEST_CONTAINER:/tmp/compose-results.xml" ci-results/compose.xml
                        exit "$test_exit"
                    '''
                    junit 'ci-results/compose.xml'
                }
            }
            post {
                failure {
                    script {
                        if (fileExists('ci-results/compose.xml')) {
                            junit 'ci-results/compose.xml'
                        }
                    }
                }
            }
        }

        stage('Generate and Send Report') {
            when {
                expression { fileExists('ci-results/docker.xml') }
            }
            steps {
                // make_report.py reads results.xml. Use one suite so the
                // three portal tests are counted once in the JSON report.
                sh '''
                    cp ci-results/docker.xml results.xml
                    python3 -m venv .ci-venv
                    .ci-venv/bin/python -m pip install -r requirements.txt
                    export GITHUB_REF_NAME="${GIT_BRANCH#origin/}"
                    export GITHUB_RUN_ID="$BUILD_NUMBER"
                    .ci-venv/bin/python make_report.py
                '''

                archiveArtifacts artifacts: 'results.xml,report-output.json',
                                 fingerprint: true

                withCredentials([string(
                    credentialsId: 'fa23-bse-026-report-token',
                    variable: 'REPORT_TOKEN'
                )]) {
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

        stage('Deploy Portal') {
            when {
                expression { currentBuild.currentResult == 'SUCCESS' }
            }
            steps {
                sh '''
                    docker compose up -d --no-build --no-deps portal
                    docker compose ps portal
                '''
            }
        }
    }

    post {
        always {
            script {
                if (env.TEST_PROJECT) {
                    sh '''
                        for container in "$DOCKER_TEST_CONTAINER" "$COMPOSE_TEST_CONTAINER"; do
                            if docker container inspect "$container" >/dev/null 2>&1; then
                                docker rm -f "$container"
                            fi
                        done

                        docker compose -p "$TEST_PROJECT" --profile test down
                    '''
                }
            }
        }
    }
}