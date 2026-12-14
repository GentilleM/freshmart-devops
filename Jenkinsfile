pipeline {
    agent any

    environment {
        IMAGE_TAG        = "${env.BUILD_NUMBER}"
        BACKEND_IMAGE    = "freshmart-backend"
        FRONTEND_IMAGE   = "freshmart-frontend"
        POSTGRES_USER    = "freshmart"
        POSTGRES_PASSWORD= "freshmart_secret"
        POSTGRES_DB      = "freshmart_test_db"
    }

    stages {
        stage('1. Checkout') {
            steps {
                checkout scm
                echo "Checked out FreshMart source code - Build #${IMAGE_TAG}"
            }
        }

        stage('2. Build Docker Images') {
            steps {
                sh '''
                    docker build -t ${BACKEND_IMAGE}:${IMAGE_TAG} -t ${BACKEND_IMAGE}:latest ./backend
                    docker build -t ${FRONTEND_IMAGE}:${IMAGE_TAG} -t ${FRONTEND_IMAGE}:latest ./frontend
                '''
            }
        }

        stage('3. Static Application Security Testing (SAST)') {
            steps {
                sh '''
                    # Python SAST scan with Bandit inside backend container
                    docker run --rm ${BACKEND_IMAGE}:${IMAGE_TAG} bandit -r app/ -ll

                    # Container & Dependency Vulnerability Scan with Trivy (if installed on Jenkins agent)
                    if command -v trivy >/dev/null 2>&1; then
                        trivy image --exit-code 1 --severity CRITICAL ${BACKEND_IMAGE}:${IMAGE_TAG}
                        trivy image --exit-code 1 --severity CRITICAL ${FRONTEND_IMAGE}:${IMAGE_TAG}
                    else
                        echo "Trivy not installed on agent; skipping image CVE gate."
                    fi
                '''
            }
        }

        stage('4. Automated Unit & Integration Tests') {
            steps {
                sh '''
                    docker network create freshmart-ci-${IMAGE_TAG} || true
                    docker run -d --name pg-ci-${IMAGE_TAG} \
                        --network freshmart-ci-${IMAGE_TAG} \
                        -e POSTGRES_USER=${POSTGRES_USER} \
                        -e POSTGRES_PASSWORD=${POSTGRES_PASSWORD} \
                        -e POSTGRES_DB=${POSTGRES_DB} \
                        -v "${WORKSPACE}/database/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" \
                        postgres:16-alpine

                    sleep 8

                    docker run --rm \
                        --network freshmart-ci-${IMAGE_TAG} \
                        -e DATABASE_URL=postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@pg-ci-${IMAGE_TAG}:5432/${POSTGRES_DB} \
                        -e RUN_DB_TESTS=true \
                        ${BACKEND_IMAGE}:${IMAGE_TAG} pytest -v
                '''
            }
            post {
                always {
                    sh '''
                        docker rm -f pg-ci-${IMAGE_TAG} || true
                        docker network rm freshmart-ci-${IMAGE_TAG} || true
                    '''
                }
            }
        }

        stage('5. Deploy to FreshMart System (Zero-Downtime)') {
            when {
                branch 'main'
            }
            steps {
                sh '''
                    export APP_VERSION=${IMAGE_TAG}
                    docker compose up -d --no-deps --build backend frontend
                    docker compose ps
                '''
            }
        }
    }

    post {
        success {
            echo "FreshMart pipeline succeeded for build #${IMAGE_TAG}!"
        }
        failure {
            echo "FreshMart pipeline failed. Deployment halted to protect POS operations."
        }
    }
}
