pipeline {
    agent any

    stages {
       /* stage('Clone Repository') {
            steps {
                git branch: 'main', credentialsId: 'f5451649-b2b3-441b-8a61-5a477b383f84', url: 'https://github.com/Innovatech-Technology-Solutions/TaqaBackend.git'
            }
        } */

        stage('Backup Existing FlaskApp') {
            steps {
                script {
                    def timestamp = new Date().format("dd-MM-yyyy_HHmmss")
                    def backupPath = "C:\\inetpub\\wwwroot\\Taqa_backup\\Backup_${timestamp}"
                    
                        bat """
                        mkdir "${backupPath}"
                        xcopy "C:\\inetpub\\wwwroot\\FlaskApp" "${backupPath}" /e /i
                        """
                }
            }
        }

        stage('Clean FlaskApp Folder') {
            steps {
                bat """
                for /D %%D in ("C:\\inetpub\\wwwroot\\FlaskApp\\*") do (
                    if /I NOT "%%~nxD"=="__pycache__" rd /s /q "%%D"
                )
                for %%F in ("C:\\inetpub\\wwwroot\\FlaskApp\\*") do (
                    if /I NOT "%%~nxF"=="wfastcgi.py" if /I NOT "%%~nxF"=="web.config" del /q "%%F"
                )
                """
            }
        }

        stage('Deploy to FlaskApp') {
            steps {
                bat """
                xcopy "C:\\ProgramData\\Jenkins\\.jenkins\\workspace\\TaqaBackend" "C:\\inetpub\\wwwroot\\FlaskApp" /e /i
                """
            }
        }
        stage('Install Dependencies') {
             steps {
            bat """
            pip install -r requirements.txt
            """
            }
        } 
      stage('Restart Service'){
      steps {
        script {
            def logFile = "C:\\inetpub\\wwwroot\\logs\\FastAPIService.log"
            def serviceStatus = bat(script: 'sc query FastAPIService | findstr /I "STATE"', returnStdout: true).trim()
            echo "Service Status: ${serviceStatus}"

            if (serviceStatus.contains("STOPPED")) {
                echo "FastAPIService is stopped. Starting service..."
                bat "net start FastAPIService >> \"C:\\inetpub\\wwwroot\\logs\\FastAPIService.log\" 2>&1"
            } else if (serviceStatus.contains("RUNNING")) {
                echo "FastAPIService is running. Restarting service..."
                bat '''
                net stop FastAPIService >> "C:\\inetpub\\wwwroot\\logs\\FastAPIService.log" 2>&1
                net start FastAPIService >> "C:\\inetpub\\wwwroot\\logs\\FastAPIService.log" 2>&1
                '''
            }
        }
     }
   }
 }
}


     /*
      stage('Restart Service'){
        steps {
        script {
            def serviceStatus = bat(script: 'sc query FastAPIService | findstr /I "STATE"', returnStdout: true).trim()
            echo "Service Status: ${serviceStatus}"

            if (serviceStatus.contains("STOPPED")) {
                echo "FastAPIService is stopped. Starting service..."
                bat "net start FastAPIService"
            } else if (serviceStatus.contains("RUNNING")) {
                echo "FastAPIService is running. Restarting service..."
                bat "net stop FastAPIService && net start FastAPIService"
            }
          }
        }
     }  
     
     
     
     
     
     
     
     
     
     catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE') {
                        bat """
                        mkdir "${backupPath}"
                        xcopy "C:\\inetpub\\wwwroot\\FlaskApp" "${backupPath}" /e /i
                        """
                    }
   */



        
    
