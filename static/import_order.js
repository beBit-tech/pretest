console.log(document.cookie)

function cookieValue(para){
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++){
        let cookieArr = cookies[i].trim().split('=')
        if (cookieArr[0] === para){
            return cookieArr[1]
        }
    }
}

let inputArr = document.getElementsByTagName('input')
for (let i = 0; i < inputArr.length; i++){
    inputArr[i].addEventListener("focus", () => { 
        document.getElementsByTagName('div')[0].innerHTML = ''
        document.getElementsByTagName('div')[1].innerHTML = ''
    })
}

const globalReg = /\d/g;

let form = document.getElementsByTagName('form')[0]
form.addEventListener("submit", function (e) {
  e.preventDefault();
  document.getElementsByTagName('div')[0].innerHTML = ''
  document.getElementsByTagName('div')[1].innerHTML = ''
  
  let orderNo_1 = document.getElementsByName('order_number')[0].value; /* input value*/
  let totalPrice_1 = document.getElementsByName('total_price')[0].value; /* input value*/
  let orderNo_2, totalPrice_2  /* match regex value*/
  if (orderNo_1.match(globalReg) && totalPrice_1.match(globalReg)){ /* digit in string*/
    orderNo_2 = orderNo_1.match(globalReg).join('')
    totalPrice_2 = totalPrice_1.match(globalReg).join('') 

    if (orderNo_1 === orderNo_2 && totalPrice_1 === totalPrice_2){ 
        /* if input value equals digits in string, that's positive interger */
        
        fetch("/api/submit-form/", {
            method: 'POST',
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
                'X-CSRFToken': cookieValue('csrftoken'),
            },
            mode: 'same-origin',
            body: JSON.stringify({
                'order_number': parseInt(orderNo_1),
                'total_price': parseInt(totalPrice_1),
                'ACCEPTED_TOKEN':cookieValue('ACCEPTED_TOKEN')
            })
        }) .then(function(response){
            return response.json();
        })
        .then(function(back){
            if ('data' in back){
                document.getElementsByName('order_number')[0].value = ''
                document.getElementsByName('total_price')[0].value = ''
                document.getElementsByTagName('div')[1].innerHTML = 'Inserted successully. '+JSON.stringify(back.data)
            }
            else if('msg' in back){
                document.getElementsByTagName('div')[0].innerHTML = back.msg
            }
        })
    }
    else{
        document.getElementsByTagName('div')[0].innerHTML = "It's not a positive interger";
    }
  }
  else{
    document.getElementsByTagName('div')[0].innerHTML = "It's not a positive interger";
  }
});


