import time
import subprocess
from app.agents.agent import ask_agent

class BenchmarkTask():
     def __init__(self,task_id:str,repository_path:str,description:str,command:list):

          self.task_id=task_id
          self.repository_path=repository_path
          self.description=description
          self.command=command

class EvaluationResult():
     def __init__(self,task_id:str,success:bool,test_result:dict,repair_attempts:int,execution_time:float):

          self.task_id=task_id
          self.success=success
          self.test_result=test_result
          self.repair_attempts=repair_attempts
          self.execution_time=execution_time

class BenchmarkRunner():
     def run_task(self,task:BenchmarkTask)->EvaluationResult:

          start_time=time.time()

          agent_result=ask_agent(self.description,self.repository_path)

          test_process=subprocess.run(task.command,cwd=self.repository_path,capture_output=True,text=True)

          execution_time=time.time() - start_time

          success=test_process.returncode==0

          test_result={
               "success": success,
               "return_code":test_process.returncode,
               "stdout":test_process.stdout,
               "stderr": test_process.stderr
          }

          return EvaluationResult(
            task_id=task.task_id,
            success=success,
            test_result=test_result,
            repair_attempts=agent_result["repair_attempts"],
            execution_time=execution_time
        )

     def run(self,tasks:list)->list:
        eval_results=[]
        for task in tasks:
            eval_result=self.run_task(task)
            eval_results.append(eval_result)
        return eval_results

     def generate_report(self,results:list)->dict:
        successful_tasks=0
        total_repair_attempts=0
        total_execution_time=0
        total_task=len(results) 
        for result in results:
            repair_attempt=result.repair_attempts
            total_repair_attempts+=repair_attempt
            execution_time=result.execution_time
            total_execution_time+=execution_time
            if result.success:
                successful_tasks+=1
        failed_tasks=total_task-successful_tasks 
        success_rate=0 if total_task==0 else (successful_tasks/total_task)*100 
        average_repair_attempt=0 if total_task ==0 else total_repair_attempts/total_task
        average_execution_time=0 if total_task==0 else total_execution_time/total_task

        return{
            "total_task": total_task,
            "successful_task":successful_tasks,
            "failed_task":failed_tasks,
            "success_rate":success_rate,
            "average_repair_attempts":average_repair_attempt,
            "average_execution_time":average_execution_time
        }
        
               
          

    