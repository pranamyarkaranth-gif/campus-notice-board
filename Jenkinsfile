pipeline {
    agent any

    environment {
        PATH = "C:\\Program Files\\Docker\\Docker\\resources\\bin;${env.PATH}"
        KUBECONFIG = "C:\\Users\\Pranamya R\\.kube\\config"
    }

    stages {
        stage('Checkout SCM') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                bat 'docker build -t campus-notice-board:latest .'
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                bat 'kubectl apply -f k8s/deployment.yml'
                bat 'kubectl apply -f k8s/service.yml'
                bat 'kubectl rollout restart deployment/notice-board'
                bat 'kubectl rollout status deployment/notice-board'
            }
        }
    }

    post {
        success {
            slackSend(
                channel: '#devops-alerts',
                color: 'good',
                message: "SUCCESS: Campus Notice Board build #${env.BUILD_NUMBER} deployed to Kubernetes!"
            )
        }
        failure {
            slackSend(
                channel: '#devops-alerts',
                color: 'danger',
                message: "FAILURE: Campus Notice Board build #${env.BUILD_NUMBER} failed. Check Jenkins logs."
            )
        }
    }
}
