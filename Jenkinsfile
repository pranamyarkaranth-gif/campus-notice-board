def runCmd(String cmd) {
    if (isUnix()) {
        sh cmd
    } else {
        bat cmd
    }
}

pipeline {
    agent any

    stages {
        stage('Checkout SCM') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    runCmd('docker build -t campus-notice-board:latest .')
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                script {
                    runCmd('kubectl apply -f k8s/deployment.yml')
                    runCmd('kubectl apply -f k8s/service.yml')
                    runCmd('kubectl rollout restart deployment/notice-board')
                    runCmd('kubectl rollout status deployment/notice-board --timeout=90s')
                }
            }
        }
    }

    post {
        success {
            slackSend(
                channel: '#devops-alerts',
                color: 'good',
                message: "SUCCESS: Campus Notice Board deployed! Job '${env.JOB_NAME}' (#${env.BUILD_NUMBER}) - ${env.BUILD_URL}"
            )
        }
        failure {
            slackSend(
                channel: '#devops-alerts',
                color: 'danger',
                message: "FAILURE: Campus Notice Board pipeline failed! Job '${env.JOB_NAME}' (#${env.BUILD_NUMBER}) - ${env.BUILD_URL}"
            )
        }
    }
}
