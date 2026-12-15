
pipeline {

    agent {
        label 'docker-agent'
    }

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 60, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        PROJECT_NAME = 'cloudbank'
    }

    stages {

        stage('Checkout Source Code') {
            steps {
                deleteDir()
                checkout scm

                script {
                    env.COMMIT_SHA = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()

                    env.IMAGE_TAG = "sha-${env.COMMIT_SHA}"
                }

                echo "Git Commit: ${env.COMMIT_SHA}"
                echo "Image Tag: ${env.IMAGE_TAG}"
            }
        }

        stage('Verify Build Environment') {
            steps {
                sh '''
                    set -eu

                    whoami
                    git --version
                    docker --version
                    docker info --format '{{.ServerVersion}}'
                '''
            }
        }

        stage('CI Approval') {
            steps {
                input message: "Confirm GitHub Actions CI passed for commit ${env.COMMIT_SHA}",
                      ok: 'Approve Release Build'
            }
        }

        stage('Build Account Service') {
            steps {
                sh '''
                    docker build \
                      --label org.opencontainers.image.revision="$COMMIT_SHA" \
                      -t "$PROJECT_NAME-account:$IMAGE_TAG" \
                      application/account-service
                '''
            }
        }

        stage('Build Transaction Service') {
            steps {
                sh '''
                    docker build \
                      --label org.opencontainers.image.revision="$COMMIT_SHA" \
                      -t "$PROJECT_NAME-transaction:$IMAGE_TAG" \
                      application/transaction-service
                '''
            }
        }

        stage('Build Notification Service') {
            steps {
                sh '''
                    docker build \
                      --label org.opencontainers.image.revision="$COMMIT_SHA" \
                      -t "$PROJECT_NAME-notification:$IMAGE_TAG" \
                      application/notification-service
                '''
            }
        }

        stage('Verify Docker Images') {
            steps {
                sh '''
                    set -eu

                    docker image inspect \
                      "$PROJECT_NAME-account:$IMAGE_TAG" \
                      --format '{{.Id}}'

                    docker image inspect \
                      "$PROJECT_NAME-transaction:$IMAGE_TAG" \
                      --format '{{.Id}}'

                    docker image inspect \
                      "$PROJECT_NAME-notification:$IMAGE_TAG" \
                      --format '{{.Id}}'
                '''
            }
        }

        stage('Generate Release Manifest') {
            steps {
                sh '''
                    set -eu

                    {
                        echo "Commit: $COMMIT_SHA"
                        echo "Build: $BUILD_NUMBER"

                        for SERVICE in account transaction notification
                        do
                            IMAGE="$PROJECT_NAME-$SERVICE:$IMAGE_TAG"
                            IMAGE_ID=$(docker image inspect "$IMAGE" --format '{{.Id}}')

                            echo "$IMAGE $IMAGE_ID"
                        done
                    } > release-images.txt

                    cat release-images.txt
                '''

                archiveArtifacts artifacts: 'release-images.txt',
                                 fingerprint: true
            }
        }
    }

    post {

        success {
            echo 'CloudBank release images built successfully.'
        }

        failure {
            echo 'CloudBank release pipeline failed.'
        }

        always {
            echo "Pipeline execution completed."
        }
    }
}

