class AgentState:
    def __init__(self,user_request:str,repository_path:str):
        self.user_request=user_request
        self.repository_path=repository_path
        self.repository_results = []
        self.plan = None
        self.implementation=None
        self.results=[]
        self.changes=[]
        self.repair_attempts=0
        self.repairing=None
        self.test_result=None
        self.rollback_result=None
        self.git_status=None
        self.git_diff=None
        self.commit_result=None
        self.observability_summary = None