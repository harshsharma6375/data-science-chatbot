from flask import render_template, request
import boto3

def app():
    if request.method == 'POST':
        aws_access_key_id = request.form['aws_access_key_id']
        aws_secret_access_key = request.form['aws_secret_access_key']
        region_name = request.form['region_name']
        instance_id = request.form['instance_id']
        action = request.form['action']

        try:
            ec2 = boto3.client('ec2',
                               aws_access_key_id=aws_access_key_id,
                               aws_secret_access_key=aws_secret_access_key,
                               region_name=region_name)

            if action == 'Start Instance':
                ec2.start_instances(InstanceIds=[instance_id])
                message = "Instance started successfully!"
            elif action == 'Stop Instance':
                ec2.stop_instances(InstanceIds=[instance_id])
                message = "Instance stopped successfully!"
            else:
                message = "Invalid action!"

        except Exception as e:
            message = f"Error: {e}"

        return render_template('cloud_task_automation.html', message=message)

    return render_template('cloud_task_automation.html')