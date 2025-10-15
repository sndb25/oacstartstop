import io
import json
import logging

from fdk import response


def handler(ctx, data: io.BytesIO = None):
import io
import json
import logging
import base64
import oci

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def get_oac_client():
    signer = oci.auth.signers.get_resource_principals_signer()
    return oci.analytics.AnalyticsClient(config={}, signer=signer)

def get_secrets_client():
    signer = oci.auth.signers.get_resource_principals_signer()
    return oci.secrets.SecretsClient(config={}, signer=signer)

def get_secret_value(secret_id):
    secrets_client = get_secrets_client()
    secret_bundle = secrets_client.get_secret_bundle(secret_id)
    secret_content = base64.b64decode(secret_bundle.data.secret_bundle_content.content)
    return secret_content.decode("utf-8")

def get_instance_status(ocid):
    oac_client = get_oac_client()
    instance = oac_client.get_analytics_instance(ocid)
    return instance.data.lifecycle_state

def start_instance(ocid):
    oac_client = get_oac_client()
    return oac_client.start_analytics_instance(ocid)

def stop_instance(ocid):
    oac_client = get_oac_client()
    return oac_client.stop_analytics_instance(ocid)

def handler(ctx, data: io.BytesIO = None):
    try:
        body = json.loads(data.getvalue()) if data else {}
        force_action = body.get("force_action", None)

        secret_id = "ocid1.vaultsecret.oc1.phx.ocid1.vaultsecret.oc1.iad.amaaaaaaahgdbkyafk2uvdqzlpqo7y57krqpid3hxrp53cexpba6ot53ewoq"
        ocid = get_secret_value(secret_id)
        logger.info(f"OAC OCID retrieved: {ocid}")

        status = get_instance_status(ocid)
        logger.info(f"Current OAC status: {status}")

        if force_action == "stop" or (not force_action and status == "ACTIVE"):
            stop_instance(ocid)
            result = "OAC instance stopping..."
        elif force_action == "start" or (not force_action and status == "INACTIVE"):
            start_instance(ocid)
            result = "OAC instance starting..."
        else:
            result = f"No action taken. Current state: {status}"

        logger.info(result)
        return json.dumps({"message": result})

    except Exception as e:
        logger.error(f"Function error: {e}")
        return json.dumps({"error": str(e)})