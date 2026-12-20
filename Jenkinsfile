// Jenkins pipeline: test -> build -> scan -> (push) -> update GitOps manifest.
// Registry push is guarded: it only runs when REGISTRY credentials exist in
// Jenkins, so the pipeline stays green on a free/local Jenkins.
pipeline {
  agent any
  environment {
    IMAGE = "fintech-payment-api"
    TAG = "${env.BUILD_NUMBER}"
  }
  stages {
    stage('Test') {
      steps { sh 'python3 -m unittest discover -s app/tests -v' }
    }
    stage('Build image') {
      steps { sh "docker build -t ${IMAGE}:${TAG} ." }
    }
    stage('Security scan (Trivy)') {
      steps {
        // Fail the build on HIGH/CRITICAL vulnerabilities in the image.
        sh "trivy image --severity HIGH,CRITICAL --exit-code 1 ${IMAGE}:${TAG}"
      }
    }
    stage('Push image') {
      when { expression { return env.REGISTRY_URL } }
      steps {
        withCredentials([usernamePassword(credentialsId: 'registry-creds',
            usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {
          sh '''
            echo "$REG_PASS" | docker login "$REGISTRY_URL" -u "$REG_USER" --password-stdin
            docker tag ${IMAGE}:${TAG} ${REGISTRY_URL}/${IMAGE}:${TAG}
            docker push ${REGISTRY_URL}/${IMAGE}:${TAG}
          '''
        }
      }
    }
    stage('GitOps handoff') {
      steps {
        echo "Argo CD watches helm/fintech-payment - bump image.tag to ${TAG} in Git to deploy."
      }
    }
  }
  post {
    always { sh "docker rmi ${IMAGE}:${TAG} || true" }
  }
}
