pipeline{
    agent any
    environment{
        PATH = "/opt/homebrew/bin:/usr/local/bin:/Users/sindhu/.docker/bin:${env.PATH}"
    }
    stages{
        stage('Verify Environment'){
            steps{
                sh 'git --version'
                sh 'docker --version'
                sh 'docker ps'
            }
        }
        stage('Build Docker Image'){
            steps{
                sh 'docker build -t it-support-ticket-system:jenkins .'
            }
        }
    }
    post{
        success{
            echo 'Pipeline Completed Successfully'
        }
        failure{
            echo 'Pipeline Failed!'
        }
    }
}