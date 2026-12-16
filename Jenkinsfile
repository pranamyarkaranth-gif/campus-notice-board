pipeline {
    agent any

    environment {
        PATH = "C:\\Users\\Pranamya R\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin;${env.PATH}"
        KUBECONFIG = "C:\\Users\\Pranamya R\\.kube\\config"
    }

    stages {
        stage('1. Checkout Code') {
            steps {
                checkout scm
            }
        }

        stage('2. Verify Python App') {
            steps {
                bat 'python -m py_compile app.py'
            }
        }

        stage('3. Build Docker Image') {
            steps {
                bat 'docker build -t campus-notice-board:latest .'
            }
        }

        stage('4. Deploy to Kubernetes') {
            steps {
                bat 'kubectl apply -f k8s/deployment.yml'
                bat 'kubectl apply -f k8s/service.yml'
                bat 'kubectl rollout restart deployment/notice-board'
                bat 'kubectl rollout status deployment/notice-board'
            }
        }

        stage('5. Verify Running Pods') {
            steps {
                bat 'kubectl get pods'
                bat 'kubectl get svc'
            }
        }
    }

    post {
        success {
            echo "SUCCESS: Campus Notice Board build #${env.BUILD_NUMBER} deployed to Kubernetes!"
        }
        failure {
            echo "FAILURE: Campus Notice Board build #${env.BUILD_NUMBER} failed. Check Jenkins logs."
        }
    }
}
