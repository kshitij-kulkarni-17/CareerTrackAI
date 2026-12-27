from django.db import transaction

from .models import(
    JobApplication,JobStatusHistory,
    
)


class JobApplicationService:

    @staticmethod
    @transaction.atomic
    def create_application(serializer,user):


        job = serializer.save(user=user)

        JobStatusHistory.objects.create(
            job_application=job,
            previous_status=None,
            new_status=job.status,
            changed_by=user
        )

        return job


    @staticmethod
    @transaction.atomic
    def update_application(serializer,user):

        job = (
            JobApplication.objects.select_for_update().get(
                pk=serializer.instance.pk,
                user=user
            )
        )


        previous_status = job.status

        locked_serializer = serializer.__class__(
            instance=job,
            data=serializer.initial_data,
            partial=serializer.partial,
            context=serializer.context
        )

        locked_serializer.is_valid(
            raise_exception=True
        )

        updated_job = locked_serializer.save()


        if previous_status != updated_job.status:

            JobStatusHistory.objects.create(
                job_application=updated_job,
                previous_status=previous_status,
                new_status=updated_job.status,
                changed_by=user
            )

        # Keep the original serializer's response
        # synchronized with the updated instance.
        serializer.instance = updated_job

        return updated_job           