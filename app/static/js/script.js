

function redo() {
    console.log("REDO!!!");
    if (redoStack.length > 0) {
        var poppedState = redoStack.pop();
        stateStack.push(poppedState);
        expanded = stateStack[stateStack.length - 1].slice();
        render(dotSrc);
    }
}

   $(document).ready(function(){

    $("#button1").click(function(){
        $("#mytable2").hide();

        $.ajax({
            url:'app.php',
            type: "GET",
            data: ""
            dataType: 'json',
            success: function(data){
                $.each(data, function(key, value){
                    $("table #mytable1").append("<tr><td>" +
                                        "ID :" + value.ID +
                                        "Name :"+ value.Name +
                                        "Age :" + value.Age + 
                                        "</td><tr>");
                                       .........
                });
            }
        });
    });


    $("#button2").click(function(){
        $("#mytable1").hide();

        $.ajax({
            url:'app.php',
            type: "GET",
            data: ""
            dataType: 'json',
            success: function(data){
                $.each(data, function(key, value){
                    $("table #mytable2").append("<tr><td>" +
                                        "ID :" + value.ID +
                                        "Name :"+ value.Name +
                                        "Age :" + value.Age + 
                                        "</td><tr>");
                                       .........
                });
            }
        });
    });
 });