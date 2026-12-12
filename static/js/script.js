function toggleTheme(){

document.body.classList.toggle("light");

}

// Live Clock Update Cycle Tracker
function updateClock(){
    const now = new Date();
    const clockElement = document.getElementById("clock");
    if(clockElement) {
        clockElement.innerHTML = now.toLocaleTimeString();
    }
}
setInterval(updateClock, 1000);
updateClock();

// Matrix Particle Animation Array System Engine Base
for(let i=0; i<40; i++){
    let particle = document.createElement("div");
    particle.style.position = "fixed";
    particle.style.width = "4px";
    particle.style.height = "4px";
    particle.style.borderRadius = "50%";
    particle.style.background = "#00ff88";
    particle.style.left = Math.random() * 100 + "vw";
    
    let startY = Math.random() * 100;
    particle.style.top = startY + "vh";
    particle.style.opacity = ".3";
    particle.style.pointerEvents = "none";
    particle.style.zIndex = "-1";
    
    document.body.appendChild(particle);
    animate(particle, startY);
}

function animate(p, currentY){
    setInterval(() => {
        currentY -= 0.2;
        if(currentY < 0){
            currentY = 100;
        }
        p.style.top = currentY + "vh";
    }, 50);
}

function addTask(){

let input =
document.getElementById("taskInput");

let list =
document.getElementById("taskList");

if(input.value==="") return;

let li =
document.createElement("li");

li.innerHTML=input.value;

list.appendChild(li);

input.value="";

}

const ctx =
document.getElementById("activityChart");

new Chart(ctx,{

type:"line",

data:{

labels:[
"Mon",
"Tue",
"Wed",
"Thu",
"Fri"
],

datasets:[{

label:"Activity",

data:[
12,
19,
8,
15,
25
]

}]

}

});