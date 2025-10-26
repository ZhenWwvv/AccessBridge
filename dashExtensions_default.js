window.dashExtensions = Object.assign({}, window.dashExtensions, {
    default: {
        function0: function(feature, context) {
                const {
                    classes,
                    colorscale,
                    style,
                    colorProp
                } = context.hideout; // get props from hideout
                const value = feature.properties[colorProp]; // get value that determines the color

                for (let i = 0; i < classes.length; ++i) {
                    if (value <= classes[i]) {
                        style.fillColor = colorscale[i]; // set the fill color according to the class
                        break; // exit loop once color is assigned
                    }
                    if (i == classes.length - 1) {
                        style.fillColor = colorscale[i]
                    }
                }

                return style;
            }

            ,
        function1: function(feature, context) {
            const {
                classes,
                colorscale,
                style,
                colorProp
            } = context.hideout;
            const value = feature.properties[colorProp];
            for (let i = 0; i < classes.length; ++i) {
                if (value <= classes[i]) {
                    style.fillColor = colorscale[i];
                    break;
                }
                if (i == classes.length - 1) {
                    style.fillColor = colorscale[i]
                }
            }
            return style;
        }

    }
});