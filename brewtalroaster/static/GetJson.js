    function getJson(url, callback) {
        const xhr = new XMLHttpRequest();
        xhr.open('GET', url, true);
        xhr.responseType = 'json';
        xhr.onabort = function () {
            console.log("abort " + xhr.status);
            callback(xhr.status, xhr.response);
        };
        xhr.onerror = function () {
            console.log("error " + xhr.status);
            callback(xhr.status, xhr.response);
        };
        xhr.onload = function () {
            const status = xhr.status;
            if (status === 200) {
                callback(null, xhr.response);
            } else {
                callback(status, xhr.response);
            }
        };
        xhr.send();
    }