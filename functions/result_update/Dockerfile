FROM public.ecr.aws/lambda/python:3.11

COPY functions ${LAMBDA_TASK_ROOT}/functions

CMD ["functions.result_update.handler.lambda_handler"]
