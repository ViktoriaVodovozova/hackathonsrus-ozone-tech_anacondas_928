from pathlib import Path
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle, Circle
from .fsm import SortFSM
from .models import SortItem, SortResult, SortState
from .planner import MotionPlanner, normalize_zone, ZONE_POSITIONS

class DigitalTwin:
    def __init__(self, fps=12, speed_factor=1.0):
        self.fps=int(fps)
        self.speed_factor=float(speed_factor)
        self.planner=MotionPlanner()

    @staticmethod
    def _interp(plan, fps, speed_factor):
        frames=[]
        for a,b in zip(plan, plan[1:]):
            n=max(2, int(b.duration_s*fps/max(speed_factor, 1e-6)))
            for t in np.linspace(0,1,n,endpoint=False):
                frames.append((
                    a.x+(b.x-a.x)*t,
                    a.y+(b.y-a.y)*t,
                    b.gripper_closed if t>0.5 else a.gripper_closed,
                    b.state,
                ))
        last=plan[-1]
        frames.append((last.x,last.y,last.gripper_closed,last.state))
        return frames

    @staticmethod
    def _draw_world(ax):
        ax.set_xlim(0,10); ax.set_ylim(0,4); ax.set_aspect('equal')
        ax.set_title('Цифровой двойник роботизированной сортировки')
        ax.set_xlabel('X, условные единицы'); ax.set_ylabel('Y, условные единицы')
        ax.add_patch(Rectangle((0.4,1.55),4.0,0.9,alpha=.25))
        ax.text(2.4,1.45,'Конвейер',ha='center',va='top')
        labels={'ACCEPT':'Приёмка','REPACK':'Переупаковка','OVERSIZE':'Негабарит'}
        for zone,(x,y) in ZONE_POSITIONS.items():
            if zone=='REJECT': continue
            ax.add_patch(Rectangle((x-.65,y-.4),1.3,.8,alpha=.20))
            ax.text(x,y,labels.get(zone,zone),ha='center',va='center',fontsize=9)
        ax.add_patch(Circle((5,3.65),.16,alpha=.4))
        ax.text(5,3.92,'База манипулятора',ha='center',fontsize=8)
        ax.grid(alpha=.15)

    def animate_item(self, item: SortItem, output_path: str|Path, show=False) -> SortResult:
        output_path=Path(output_path); output_path.parent.mkdir(parents=True,exist_ok=True)
        plan=self.planner.plan(item)
        frames=self._interp(plan,self.fps,self.speed_factor)
        fsm=SortFSM()
        fig,ax=plt.subplots(figsize=(10,4.8)); self._draw_world(ax)
        arm,=ax.plot([],[],lw=3,marker='o')
        obj,=ax.plot([0.65],[2.0],marker='s',markersize=12)
        status=ax.text(.02,.97,'',transform=ax.transAxes,va='top',family='monospace')
        info=ax.text(.02,.05,f'{item.object_name} → {normalize_zone(item.target_zone)}',transform=ax.transAxes)
        pickup=np.array(self.planner.pickup)
        carried=False
        previous_state=SortState.IDLE

        def update(k):
            nonlocal carried, previous_state
            x,y,closed,state=frames[k]
            if state!=previous_state:
                try:
                    if state not in fsm.history:
                        fsm.transition(state)
                except ValueError:
                    pass
                previous_state=state
            arm.set_data([5.0,x],[3.65,y])
            if closed and state in (SortState.PICK,SortState.TRANSFER,SortState.PLACE): carried=True
            if carried:
                obj.set_data([x],[y-.12])
            else:
                conv_x=min(pickup[0],.65+k*.045)
                obj.set_data([conv_x],[2.0])
            if state==SortState.PLACE and not closed:
                carried=False
                target=ZONE_POSITIONS[normalize_zone(item.target_zone)]
                obj.set_data([target[0]],[target[1]])
            status.set_text(f'State: {state.value}\nGripper: {"CLOSED" if closed else "OPEN"}\nFrame: {k+1}/{len(frames)}')
            return arm,obj,status,info
        anim=FuncAnimation(fig,update,frames=len(frames),interval=1000/self.fps,blit=False)
        anim.save(output_path,writer=PillowWriter(fps=self.fps))
        if show: plt.show()
        plt.close(fig)
        cycle=sum(w.duration_s for w in plan)/max(self.speed_factor,1e-6)
        return SortResult(item.object_name,item.file_name,item.category_name,
                          normalize_zone(item.target_zone),'SUCCESS',cycle,
                          self.planner.path_distance(plan),SortState.COMPLETE.value)

    def run_batch(self, items, output_dir, max_animations=3):
        output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
        results=[]
        for i,item in enumerate(items):
            try:
                gif=output_dir/f'{i+1:02d}_{Path(item.file_name).stem}_digital_twin.gif'
                if i < max_animations:
                    result=self.animate_item(item,gif)
                else:
                    plan=self.planner.plan(item)
                    result=SortResult(item.object_name,item.file_name,item.category_name,
                        normalize_zone(item.target_zone),'SUCCESS',
                        sum(w.duration_s for w in plan)/self.speed_factor,
                        self.planner.path_distance(plan),SortState.COMPLETE.value)
            except Exception as exc:
                result=SortResult(item.object_name,item.file_name,item.category_name,
                    normalize_zone(item.target_zone),'ERROR',0,0,SortState.ERROR.value,str(exc))
            results.append(result)
        return pd.DataFrame([r.__dict__ for r in results])
