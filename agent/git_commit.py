import subprocess
import logging
import os
from datetime import datetime
from typing import Dict, Any
from agent.config.ssh_config import ssh_config

logger = logging.getLogger(__name__)


def verify_git_config() -> Dict[str, Any]:
    """Verify and setup Git configuration for successful push."""
    try:
        # Check if Git is configured with user identity
        try:
            name_result = subprocess.run(["git", "config", "user.name"],
                                         capture_output=True,
                                         text=True,
                                         check=True)
            email_result = subprocess.run(["git", "config", "user.email"],
                                          capture_output=True,
                                          text=True,
                                          check=True)

            user_name = name_result.stdout.strip()
            user_email = email_result.stdout.strip()

            if not user_name or not user_email:
                raise subprocess.CalledProcessError(1, "git config")

        except subprocess.CalledProcessError:
            # Set default Git configuration
            subprocess.run(["git", "config", "user.name", "DevSkyy Agent"],
                           check=True)
            subprocess.run([
                "git", "config", "user.email",
                "devskyy@theskyy-rose-collection.com"
            ],
                           check=True)
            user_name = "DevSkyy Agent"
            user_email = "devskyy@theskyy-rose-collection.com"

        # Check Git repository status
        repo_status = subprocess.run(["git", "status", "--porcelain"],
                                     capture_output=True,
                                     text=True,
                                     check=True)

        # Check remote configuration
        remote_result = subprocess.run(["git", "remote", "-v"],
                                       capture_output=True,
                                       text=True,
                                       check=True)

        # Setup SSH configuration if needed
        ssh_setup = ssh_config.setup_ssh_key()

        return {
            "status": "configured",
            "user_name": user_name,
            "user_email": user_email,
            "has_changes": bool(repo_status.stdout.strip()),
            "remote_configured": bool(remote_result.stdout.strip()),
            "ssh_configured": ssh_setup["status"] == "success",
            "ready_for_push": True,
            "message": "Git configuration verified and ready for push"
        }

    except Exception as e:
        logger.error(f"Git configuration verification failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "ready_for_push": False,
            "message": "Git configuration needs attention"
        }


def commit_fixes(fixed_code: Dict[str, Any]) -> Dict[str, Any]:
    """Commit fixes to git repository."""
    try:
        # Add all changes
        subprocess.run(["git", "add", "."], check=True, capture_output=True)

        # Create commit message
        commit_message = f"DevSkyy Auto-Fix: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        if isinstance(fixed_code, dict) and "fixes_applied" in fixed_code:
            fixes = fixed_code["fixes_applied"]
            if fixes:
                commit_message += f" - Applied: {', '.join(fixes)}"

        # Commit changes
        result = subprocess.run(["git", "commit", "-m", commit_message],
                                check=True,
                                capture_output=True,
                                text=True)

        logger.info(f"✅ Successfully committed fixes: {commit_message}")
        return {
            "status": "success",
            "commit_message": commit_message,
            "timestamp": datetime.now().isoformat()
        }

    except subprocess.CalledProcessError as e:
        logger.warning(f"⚠️ Git commit failed: {e}")
        return {
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Unexpected error during commit: {e}")
        return {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


def commit_all_changes() -> Dict[str, Any]:
    """Commit all current changes to git repository."""
    try:
        # Verify Git configuration first
        config_check = verify_git_config()
        if not config_check["ready_for_push"]:
            return {
                "status": "config_error",
                "error": config_check.get("error",
                                          "Git not properly configured"),
                "config_status": config_check,
                "timestamp": datetime.now().isoformat()
            }
        # Check if there are changes to commit
        status_result = subprocess.run(["git", "status", "--porcelain"],
                                       check=True,
                                       capture_output=True,
                                       text=True)

        if not status_result.stdout.strip():
            return {
                "status": "no_changes",
                "message": "No changes to commit",
                "timestamp": datetime.now().isoformat()
            }

        # Add all changes
        subprocess.run(["git", "add", "."], check=True, capture_output=True)

        # Create commit message
        commit_message = f"DevSkyy Platform Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        # Commit changes
        commit_result = subprocess.run(["git", "commit", "-m", commit_message],
                                       check=True,
                                       capture_output=True,
                                       text=True)

        # Try to push to origin
        try:
            push_result = subprocess.run(["git", "push", "origin", "main"],
                                         check=True,
                                         capture_output=True,
                                         text=True)
            push_status = "success"
        except subprocess.CalledProcessError as push_error:
            logger.warning(f"⚠️ Git push failed: {push_error}")
            push_status = "push_failed"

        logger.info(f"✅ Successfully committed all changes: {commit_message}")
        return {
            "status": "success",
            "commit_message": commit_message,
            "push_status": push_status,
            "timestamp": datetime.now().isoformat()
        }

    except subprocess.CalledProcessError as e:
        logger.warning(f"⚠️ Git operation failed: {e}")
        return {
            "status": "failed",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Unexpected error during commit: {e}")
        return {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
