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
    }

    stages {
        stage('Verify Environment') {
            steps {
                sh 'git --version'
                sh 'docker --version'
                sh 'docker ps'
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

                    curl --fail --retry 10 \
                        --retry-connrefused --retry-delay 2 \
                        http://localhost:8001/health

                    curl --fail \
                        http://localhost:8001/version
                '''
            }

            post {
                always {
                    sh 'docker rm -f $TEST_CONTAINER || true'
                }
            }
        }

        stage('Deploy Application') {
            steps {
                sh '''
                    docker rm -f $CONTAINER_NAME || true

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
                    curl --fail --retry 10 \
                        --retry-connrefused --retry-delay 2 \
                        http://localhost:8000/health

                    curl --fail \
                        http://localhost:8000/version

                    docker ps
                '''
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
    }
}