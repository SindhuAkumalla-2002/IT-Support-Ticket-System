pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    environment {
        PATH = "/opt/homebrew/bin:/usr/local/bin:/Users/sindhu/.docker/bin:${env.PATH}"
        IMAGE_NAME = "it-support-ticket-system:jenkins"
        CONTAINER_NAME = "it-support-container"
        TEST_CONTAINER = "it-support-test"
        DOCKERHUB_REPO = "it-support-ticket-system"
    }

    stages {

        stage('Verify Environment') {
            steps {
                sh 'git --version'
                sh 'docker --version'
                sh 'python3 --version'
                sh 'docker ps'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .jenkins-venv

                    .jenkins-venv/bin/python -m pip install --upgrade pip

                    .jenkins-venv/bin/python -m pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Run Pytest') {
            steps {
                sh '''
                    .jenkins-venv/bin/python -m pytest -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t $IMAGE_NAME .'
            }
        }

        stage('Test Application') {
            steps {
                sh '''
                    docker rm -f $TEST_CONTAINER || true

                    docker run -d \
                        -p 127.0.0.1:8001:8000 \
                        --name $TEST_CONTAINER \
                        $IMAGE_NAME

                    echo "Waiting for test application..."

                    curl --fail --retry 10 \
                        --retry-all-errors --retry-delay 2 \
                        --max-time 5 \
                        http://127.0.0.1:8001/health

                    curl --fail --max-time 5 \
                        http://127.0.0.1:8001/version

                    echo "Application testing successful!"
                '''
            }

            post {
                always {
                    sh 'docker logs $TEST_CONTAINER || true'
                    sh 'docker rm -f $TEST_CONTAINER || true'
                }
            }
        }

        stage('Publish Docker Image') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKERHUB_USERNAME',
                        passwordVariable: 'DOCKERHUB_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x

                        export DOCKER_CONFIG="$(mktemp -d)"

                        trap 'docker logout >/dev/null 2>&1 || true; rm -rf "$DOCKER_CONFIG"' EXIT

                        echo "Logging into Docker Hub..."

                        printf '%s' "$DOCKERHUB_TOKEN" | docker login \
                            -u "$DOCKERHUB_USERNAME" \
                            --password-stdin

                        echo "Tagging Docker image..."

                        docker tag "$IMAGE_NAME" \
                            "$DOCKERHUB_USERNAME/$DOCKERHUB_REPO:latest"

                        docker tag "$IMAGE_NAME" \
                            "$DOCKERHUB_USERNAME/$DOCKERHUB_REPO:$BUILD_NUMBER"

                        echo "Publishing Docker images..."

                        docker push \
                            "$DOCKERHUB_USERNAME/$DOCKERHUB_REPO:latest"

                        docker push \
                            "$DOCKERHUB_USERNAME/$DOCKERHUB_REPO:$BUILD_NUMBER"

                        echo "Docker images published successfully!"
                    '''
                }
            }
        }

        stage('Deploy Application') {
            steps {
                sh '''
                    echo "Removing old application container..."

                    docker rm -f $CONTAINER_NAME || true

                    echo "Deploying new application container..."

                    docker run -d \
                        -p 8000:8000 \
                        --name $CONTAINER_NAME \
                        $IMAGE_NAME
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    echo "Waiting for deployed application..."

                    curl --fail --retry 10 \
                        --retry-all-errors --retry-delay 2 \
                        --max-time 5 \
                        http://127.0.0.1:8000/health

                    curl --fail --max-time 5 \
                        http://127.0.0.1:8000/version

                    docker ps

                    echo "Deployment verified successfully!"
                '''
            }

            post {
                failure {
                    sh 'docker logs $CONTAINER_NAME || true'
                }
            }
        }
    }

    post {
        success {
            echo 'CI/CD Pipeline Completed Successfully!'
        }

        failure {
            echo 'CI/CD Pipeline Failed!'
        }

        always {
            echo 'Pipeline Execution Finished!'
        }
    }
}