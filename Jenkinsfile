pipeline {
  agent any

  options {
    timestamps()
    disableConcurrentBuilds()
  }

  environment {
    APP_NAME = 'nutech-devsecops'
    APP_IMAGE = 'uas-devsecops-app'
    COVERAGE_MIN = '70'
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
      post {
        failure {
          echo 'FAILED at stage: Checkout'
        }
      }
    }

    stage('Build') {
      steps {
        sh '''
          python3 -m venv .venv-ci
          . .venv-ci/bin/activate
          python -m pip install --upgrade pip
          if [ -f app/backend/requirements.txt ]; then
            pip install -r app/backend/requirements.txt
          fi
          pip install pytest pytest-cov bandit
          python -m compileall -q app/backend
        '''
      }
      post {
        failure {
          echo 'FAILED at stage: Build'
        }
      }
    }

    stage('Unit Test') {
      steps {
        sh '''
          . .venv-ci/bin/activate
          PYTHONPATH=app/backend pytest app/backend/tests \
            --cov=app \
            --cov-report=xml:app/backend/coverage.xml \
            --cov-report=term-missing \
            --cov-fail-under=${COVERAGE_MIN}
        '''
      }
      post {
        failure {
          echo 'FAILED at stage: Unit Test (coverage < 70%)'
        }
      }
    }

    stage('SAST SonarQube') {
      steps {
        withSonarQubeEnv('SonarQube') {
          sh '''
            command -v sonar-scanner >/dev/null 2>&1
            sonar-scanner
          '''
        }
        timeout(time: 5, unit: 'MINUTES') {
          waitForQualityGate abortPipeline: true
        }
      }
      post {
        failure {
          echo 'FAILED at stage: SAST SonarQube / Quality Gate'
        }
      }
    }

    stage('Archive Artifact') {
      steps {
        sh '''
          docker build -f app/backend/Dockerfile -t ${APP_IMAGE}:${BUILD_NUMBER} app/backend
          docker save ${APP_IMAGE}:${BUILD_NUMBER} | gzip > ${APP_NAME}-${BUILD_NUMBER}.tar.gz
        '''
        archiveArtifacts artifacts: "${APP_NAME}-${BUILD_NUMBER}.tar.gz, app/backend/coverage.xml", fingerprint: true
      }
      post {
        failure {
          echo 'FAILED at stage: Archive Artifact'
        }
      }
    }

    stage('Deploy Staging') {
      steps {
        sh '''
          ansible-playbook -i infra/ansible/inventory/staging.ini infra/ansible/deploy.yml \
            --extra-vars "app_version=${BUILD_NUMBER}"
        '''
      }
      post {
        failure {
          echo 'FAILED at stage: Deploy Staging'
        }
      }
    }

    stage('Health Check Staging') {
      steps {
        sh '''
          ok=0
          for i in 1 2 3; do
            code=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/health || true)
            echo "Attempt $i: HTTP $code"
            if [ "$code" = "200" ]; then
              ok=1
              break
            fi
            sleep 30
          done
          [ "$ok" -eq 1 ]
        '''
      }
      post {
        failure {
          echo 'FAILED at stage: Health Check Staging'
        }
      }
    }

    stage('Production Gate') {
      steps {
        input message: 'Approve deploy ke PRODUCTION?', ok: 'Deploy Production'
      }
      post {
        failure {
          echo 'FAILED or rejected at stage: Production Gate'
        }
      }
    }

    stage('Deploy Production') {
      steps {
        script {
          try {
            sh '''
              ansible-playbook -i infra/ansible/inventory/production.ini infra/ansible/deploy.yml \
                --extra-vars "app_version=${BUILD_NUMBER}"
            '''
          } catch (err) {
            echo "Deploy Production gagal (${err}), menjalankan rollback..."
            sh '''
              prev_ver=$((BUILD_NUMBER - 1))
              if [ "$prev_ver" -ge 1 ]; then
                ansible-playbook -i infra/ansible/inventory/production.ini infra/ansible/deploy.yml \
                  --extra-vars "app_version=${prev_ver}" || true
              fi
            '''
            throw err
          }
        }
      }
      post {
        failure {
          echo 'FAILED at stage: Deploy Production (rollback triggered)'
        }
      }
    }
  }

  post {
    failure {
      echo "[FAILED] ${env.JOB_NAME} #${env.BUILD_NUMBER} (${env.BUILD_URL})"
    }
    success {
      echo "[SUCCESS] ${env.JOB_NAME} #${env.BUILD_NUMBER}"
    }
    cleanup {
      sh 'rm -rf .venv-ci'
    }
  }
}